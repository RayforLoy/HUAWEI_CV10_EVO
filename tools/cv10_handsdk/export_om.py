from pathlib import Path
import sys
import os
import numpy as np
import onnx
from onnx import helper, TensorProto, numpy_helper
sys.path.insert(0, str(Path(__file__).resolve().parent))
if os.environ.get("CV10_GE_PROTO_DIR"):
    sys.path.insert(0, os.environ["CV10_GE_PROTO_DIR"])
import ge_ir_pb2

DTYPES={ge_ir_pb2.DT_FLOAT:np.float32,ge_ir_pb2.DT_FLOAT16:np.float16,ge_ir_pb2.DT_INT8:np.int8,ge_ir_pb2.DT_UINT8:np.uint8,ge_ir_pb2.DT_INT16:np.int16,ge_ir_pb2.DT_UINT16:np.uint16,ge_ir_pb2.DT_INT32:np.int32,ge_ir_pb2.DT_INT64:np.int64}

def load_model(path):
    data=Path(path).read_bytes()
    graph_len=int.from_bytes(data[0x10c:0x110],'little')
    weight_len=int.from_bytes(data[0x118:0x11c],'little')
    model_start=0x11c
    weight_start=model_start+graph_len
    if data[:4]!=b'IMOD' or weight_start+weight_len!=len(data):
        raise ValueError('Unsupported OM container layout')
    model=ge_ir_pb2.ModelDef()
    model.ParseFromString(data[model_start:weight_start])
    if len(model.graph)!=1:
        raise ValueError(f'Expected one graph, got {len(model.graph)}')
    return data,weight_start,weight_len,model.graph[0]

def attr_i(op,key,default=None):
    if key not in op.attr:return default
    a=op.attr[key]
    return a.i if a.WhichOneof('value')=='i' else default

def attr_b(op,key,default=False):
    if key not in op.attr:return default
    a=op.attr[key]
    return a.b if a.WhichOneof('value')=='b' else default

def attr_s(op,key,default=''):
    if key not in op.attr:return default
    a=op.attr[key]
    return a.s.decode('utf8','replace') if a.WhichOneof('value')=='s' else default

def attr_float(op,key,default=0.0):
    if key not in op.attr:return default
    a=op.attr[key]
    return a.f if a.WhichOneof('value')=='f' else default

def attr_list_i(op,key,default=()):
    if key not in op.attr:return list(default)
    a=op.attr[key]
    return list(a.list.i) if a.WhichOneof('value')=='list' else list(default)

def const_array(op,data,weight_start,weight_len):
    if op.type!='Const':raise ValueError(f'{op.name} is not a Const')
    t=op.attr['value'].t; desc=t.desc
    if desc.dtype not in DTYPES:raise ValueError(f'{op.name}: unsupported dtype {desc.dtype}')
    raw=t.data
    if not raw:
        if 'merged_offset' not in desc.attr:raise ValueError(f'{op.name}: no inline data or merged_offset')
        off=desc.attr['merged_offset'].i
        size=desc.weight_size or desc.size
        if off<0 or size<0 or off+size>weight_len:raise ValueError(f'{op.name}: invalid weight range {off}+{size}')
        raw=data[weight_start+off:weight_start+off+size]
    arr=np.frombuffer(raw,dtype=DTYPES[desc.dtype]).copy()
    dims=list(desc.shape.dim)
    if dims and np.prod(dims,dtype=np.int64)==arr.size:
        arr=arr.reshape(dims)
    elif arr.size!=1:
        raise ValueError(f'{op.name}: shape {dims} does not match {arr.size} elements')
    return arr

def main(src,dst):
    data,weight_start,weight_len,graph=load_model(src)
    ops={o.name:o for o in graph.op}
    consts={}; initializers=[]
    for op in graph.op:
        if op.type!='Const':continue
        name=op.name+':0'; arr=const_array(op,data,weight_start,weight_len)
        consts[name]=arr
        # Convolution kernels are stored in fp16; promote to fp32 for uniform ONNX arithmetic.
        if arr.dtype==np.float16: arr=arr.astype(np.float32)
        if name.endswith('_inner_const_2:0'):
            arr=arr.reshape(-1).astype(np.float32)
        if arr.dtype==np.int32: arr=arr.astype(np.int64)
        initializers.append(numpy_helper.from_array(arr,name=name))
    aipp=next(o for o in graph.op if o.type=='Aipp')
    aipp_desc=aipp.output_desc[0]
    input_name='aipp_input'
    input_dims=list(aipp_desc.shape.dim)
    nodes=[]; value_map={'aipp_node0:0':input_name}
    value_shapes={input_name:input_dims}
    for op in graph.op:
        name=op.name; typ=op.type; out=name+':0'
        if typ in ('Data','AippConfig','Aipp','Const'):
            if typ=='Const':value_map[out]=out; value_shapes[out]=list(op.output_desc[0].shape.dim) if op.output_desc else []
            continue
        if typ=='NetOutput':continue
        ins=[value_map.get(x,x) for x in op.input if x]
        shape=list(op.output_desc[0].shape.dim) if op.output_desc else []
        if typ=='Permute':
            order=attr_list_i(op,'order')
            nodes.append(helper.make_node('Transpose',ins,[out],name=name,perm=order))
            value_map[out]=out;value_shapes[out]=shape
        elif typ=='Convolution':
            if len(ins)<3:raise ValueError(f'{name}: expected data, kernel and bias')
            pre=name+'_to_nchw'; conv=name+'_nchw'; post=out
            nodes.append(helper.make_node('Transpose',[ins[0]],[pre],name=pre,perm=[0,3,1,2]))
            attrs={'strides':attr_list_i(op,'strides',[1,1]),'dilations':attr_list_i(op,'dilations',[1,1]),'group':attr_i(op,'groups',1)}
            pad=attr_s(op,'pad_mode')
            if pad=='SAME':attrs['auto_pad']='SAME_UPPER'
            elif pad=='VALID':attrs['auto_pad']='VALID'
            else:
                p=attr_list_i(op,'pads')
                if p:attrs['pads']=p
            nodes.append(helper.make_node('Conv',[pre,ins[1],ins[2]],[conv],name=name,**attrs))
            nodes.append(helper.make_node('Transpose',[conv],[post],name=name+'_to_nhwc',perm=[0,2,3,1]))
            value_map[out]=post;value_shapes[out]=shape
            if attr_b(op,'relu_flag',False) or attr_i(op,'relu_flag',0):
                relu=out+'_relu'; nodes.append(helper.make_node('Relu',[post],[relu],name=relu));value_map[out]=relu
        elif typ=='Activation':
            if 'LeakyRelu' in name:
                nodes.append(helper.make_node('LeakyRelu',ins,[out],name=name,alpha=attr_float(op,'negative_slope',0.1)))
            elif 'Sigmoid' in name:
                nodes.append(helper.make_node('Sigmoid',ins,[out],name=name))
            elif 'Relu' in name:
                nodes.append(helper.make_node('Relu',ins,[out],name=name))
            else:raise ValueError(f'Unknown Activation node {name}')
            value_map[out]=out;value_shapes[out]=shape
        elif typ=='PoolingD':
            pre=name+'_to_nchw'; pool=name+'_nchw'
            nodes.append(helper.make_node('Transpose',[ins[0]],[pre],name=pre,perm=[0,3,1,2]))
            window=attr_list_i(op,'window',[2,2]); stride=attr_list_i(op,'stride',[2,2]); pad=attr_s(op,'pad_mode')
            attrs={'kernel_shape':window,'strides':stride}
            if pad=='SAME':attrs['auto_pad']='SAME_UPPER'
            elif pad=='VALID':attrs['auto_pad']='VALID'
            nodes.append(helper.make_node('MaxPool',[pre],[pool],name=pool,**attrs))
            nodes.append(helper.make_node('Transpose',[pool],[out],name=name+'_to_nhwc',perm=[0,2,3,1]))
            value_map[out]=out;value_shapes[out]=shape
        elif typ=='Pad':
            pads_in=ins[1]
            pairs=consts[op.input[1]]
            flat=pairs.reshape(4,2)
            pads=np.concatenate([flat[:,0],flat[:,1]]).astype(np.int64)
            p_name=name+'_pads'; initializers.append(numpy_helper.from_array(pads,name=p_name))
            nodes.append(helper.make_node('Pad',[ins[0],p_name],[out],name=name,mode='constant'))
            value_map[out]=out;value_shapes[out]=shape
        elif typ=='ResizeNearestNeighborV2':
            inp_shape=value_shapes.get(op.input[0],list(op.input_desc[0].shape.dim))
            out_shape=shape
            scales=np.asarray([1.0,1.0,out_shape[1]/inp_shape[1],out_shape[2]/inp_shape[2]],dtype=np.float32)
            scale_name=name+'_scales';initializers.append(numpy_helper.from_array(scales,name=scale_name))
            align=attr_b(op,'align_corners',False);half=attr_b(op,'half_pixel_centers',False)
            coord='align_corners' if align else ('half_pixel' if half else 'asymmetric')
            pre=name+'_to_nchw'; resized=name+'_nchw'
            nodes.append(helper.make_node('Transpose',[ins[0]],[pre],name=pre,perm=[0,3,1,2]))
            nodes.append(helper.make_node('Resize',[pre,'',scale_name],[resized],name=name,mode='nearest',coordinate_transformation_mode=coord,nearest_mode='floor'))
            nodes.append(helper.make_node('Transpose',[resized],[out],name=name+'_to_nhwc',perm=[0,2,3,1]))
            value_map[out]=out;value_shapes[out]=shape
        elif typ=='ConcatD':
            nodes.append(helper.make_node('Concat',ins,[out],name=name,axis=attr_i(op,'concat_dim',3)))
            value_map[out]=out;value_shapes[out]=shape
        else:raise ValueError(f'Unsupported GE operator {typ} at {name}')
    netout=next(o for o in graph.op if o.type=='NetOutput')
    outputs=[]
    for idx,source in enumerate(netout.input):
        mapped=value_map.get(source,source)
        outputs.append(helper.make_tensor_value_info(f'hand_head_{idx}',TensorProto.FLOAT,value_shapes.get(source,[])))
        nodes.append(helper.make_node('Identity',[mapped],[f'hand_head_{idx}'],name=f'output_{idx}'))
    graph_proto=helper.make_graph(nodes,'cv10_original_hand_detector',[helper.make_tensor_value_info(input_name,TensorProto.FLOAT,input_dims)],outputs,initializer=initializers)
    model=helper.make_model(graph_proto,producer_name='cv10-hand-sdk-om-export',opset_imports=[helper.make_opsetid('',13)])
    model.ir_version=8
    onnx.checker.check_model(model)
    onnx.save_model(model,dst)
    print(f'Wrote {dst}: {len(nodes)} ONNX nodes, {len(initializers)} constants, input={input_dims}, outputs={[o.type.tensor_type.shape.dim for o in outputs]}')

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('usage: om_to_onnx.py INPUT.om OUTPUT.onnx')
    main(sys.argv[1],sys.argv[2])
