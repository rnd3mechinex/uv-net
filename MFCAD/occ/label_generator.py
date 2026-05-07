from stringprep import map_table_b2
from occwl.io import load_step
from occwl.geometry.box import Box
from occwl.compound import Compound
from OCC.Core.gp import gp_Trsf, gp_Vec, gp_Pnt
import numpy as np
import os
import pickle
import json
from OCC.Core.TopExp import topexp
from OCC.Core.TopAbs import TopAbs_FACE
from occwl.face import Face
from OCC.Core.TopTools import TopTools_IndexedMapOfShape

labels = {'body':
          {'faces': []}}
class_labels_index = {
        0: 'rectangular_through_slot',
        1:'triangular_through_slot' ,
        2:'rectangular_passage',
        3:'triangular_passage',
        4:'6sides_passage',
        5:'rectangular_through_step',
        6:'2sides_through_step',
        7:'slanted_through_step',
        8:'rectangular_blind_step',
        9:'triangular_blind_step',
        10:'rectangular_blind_slot',
        11:'rectangular_pocket',
        12:'triangular_pocket',
	    13:'6sides_pocket',
        14:'Chamfer',
        15:'stock'
}

base_dir = os.path.dirname(__file__)
face_path = '../dataset/step/0-0-0-0-0-23.face_truth'
face_file_path = os.path.join(base_dir,face_path)
step_file_path = os.path.join(base_dir, '../dataset/step/0-0-0-0-0-23.step')
#print(os.path.exists(face_file_path))

def extract_class(path):
    if os.path.exists(path):
        with open(path,'rb') as f:
            data = pickle.load(f)
        return data
    else:
        print('File does not exist')

#def extract_label(step_path, face_path):
#    class_index = extract_class(face_path)
with open('sample_label.json','w') as f:
    try:
        if os.path.exists(step_file_path) and os.path.exists(face_file_path):
            solids = load_step(step_file_path)
            solid = solids[0]
            # extract min and max value for x,y,z(6 values) -> use box() and extract 6 values. - done
            # find geometric midpoint aka center average of min and max points(min+max/2) - done
            # calculate diagonal(measures total size) - done
            # move entire solid into center(centering)
            # resize the model(scaling)
            bbox = solid.box()
            min_points = bbox.min_point()
            max_points = bbox.max_point()
            original_midpoints = bbox.center() # it calculate the midpoint
            diagonal_value = bbox.diagonal()
            """midpoint_x = (min_points[0] + max_points[0])/2
            midpoint_y = (min_points[1] + max_points[1])/2
            midpoint_z = (min_points[2] + max_points[2])/2"""
            print(diagonal_value)
            midpoint_x = original_midpoints[0]
            midpoint_y = original_midpoints[1] 
            midpoint_z = original_midpoints[2]
            # currently diagonal is a vector,for scaling we want a scaler value(stright line between 2 corners) 
            #diagonal_lenght = np.linalg.norm(diagonal_value) # single value
            diagonal_lenght = max(diagonal_value)
            # we want the range to be bound inbetween 1 to -1 sow 1-(-1) is 2.
            # so we scale total length(diag_lenght) with 2.
            scale = 2.0/diagonal_lenght 
            mat = np.eye(4) # create a matrix with diagonally 1
            """[scale,0,0,tran_x
                0,scale,0,trans_y
                0,0,scale,trans_z
                0,0,0,1]"""
            mat[0][0] = scale
            mat[1][1] = scale
            mat[2][2] = scale
            mat[0][-1] = -scale * midpoint_x
            mat[1][-1] = -scale * midpoint_y
            mat[2][-1] = -scale * midpoint_z
            solid = solid.transform(mat)

            class_index = extract_class(face_file_path)
            map_of_face = TopTools_IndexedMapOfShape()
            topexp.MapShapes(solid.topods_shape(),TopAbs_FACE,map_of_face)
            print(map_of_face.Size())
            print(len(class_index))
            for i in range(1,map_of_face.Size()+1):
                face = Face(map_of_face.FindKey(i))
                box = face.box()
                xmin,ymin,zmin = box.min_point()
                xmax,ymax,zmax = box.max_point()
                labels['body']['faces'].append({"bbox":{"xmin":xmin,
                                                        "ymin":ymin,
                                                        "zmin":zmin,
                                                        "xmax":xmax,
                                                        "ymax":ymax,
                                                        "zmax":zmax},
                                                "segment":{
                                                        "name": class_labels_index[class_index[i-1]],
                                                        "index":class_index[i-1]

                                                }})
            json.dump(labels,f,indent=4)
                
    except Exception as e:
        print(f"An error occurred: {e}")

