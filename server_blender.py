import math
import threading 
import socket
import bpy
import json
import os
import queue
from bpy_extras import anim_utils
    # ========= CONFIG =========
JSON_PATH = "/home/espiderman/Documents/cppApps/exporDataAudio/audio_data.json"

ARMATURE_NAME = "RIG-rain"
BONE_NAME = "MSTR-Jaw"
brow_ctrl_r= "MSTR-Eyebrow.R"
brow_ctrl_l= "MSTR-Eyebrow.L"
eye_ctrl_l= "ACT-Eyelid_Upper.L"
eye_down_ctrl_l= "ACT-Eyelid_Lower.L"
eye_up_ctrl_r= "ACT-Eyelid_Upper.R"
eye_down_ctrl_r= "ACT-Eyelid_Lower.R"
head_ctrl = "FK-Head"
blink_down_eye= 0.00632
blink_up_eye= -0.021      

def switch_rig_animation(rig):
    global ARMATURE_NAME,BONE_NAME, eye_ctrl_l, eye_up_ctrl_r , eye_down_ctrl_l , eye_down_ctrl_r, blink_down_eye , blink_up_eye

    if rig == "rain" :
        ARMATURE_NAME = "RIG-rain"
        BONE_NAME = "MSTR-Jaw"
        eye_ctrl_l= "ACT-Eyelid_Upper.L"
        eye_down_ctrl_l= "ACT-Eyelid_Lower.L"
        eye_up_ctrl_r= "ACT-Eyelid_Upper.R"
        eye_down_ctrl_r= "ACT-Eyelid_Lower.R"
        blink_down_eye= 0.00632
        blink_up_eye= -0.021      

    elif rig == "snow" :
        ARMATURE_NAME = "RIG-Snow"
        BONE_NAME = "Jaw"
        eye_ctrl_l= "MSTR-Eyelid_Upper.L"
        eye_down_ctrl_l= "MSTR-Eyelid_Lower.L"
        eye_up_ctrl_r= "MSTR-Eyelid_Upper.R"
        eye_down_ctrl_r= "MSTR-Eyelid_Lower.R"
        blink_up_enye =-0.02137
        blink_down_eye =0.004255 
        
        
def hide_bone(lista):
    obj = bpy.context.object
    if obj and obj.type == 'ARMATURE':
        if bpy.context.mode != 'POSE':
            bpy.ops.object.mode_set(mode='POSE')
        for pb in obj.pose.bones:
            if pb.name in lista:
                pb.hide = False
                pb.select = True
            else:
                pb.hide = True
def get_valles_data(offset):
    with open("/home/espiderman/Documents/cppApps/exporDataAudio/audio_data.json", "r") as f:
        data = json.load(f)

    frames = data["frames"]

    valles = []

    for i in range(1, len(frames) - 1):
        prev_v = frames[i-1]["value"]
        curr_v = frames[i]["value"]
        next_v = frames[i+1]["value"]

        # valle local, ignorando ceros
        if (
            curr_v != 0 and
            curr_v < prev_v and
            curr_v < next_v
        ):
            valles.append({
                "frame": frames[i]["frame"],
                "value": curr_v
            })

    # Imprimir valles
    fram_valle = [] 
    for valle in valles:
        #print(f"Valle en frame {valle['frame']} → value = {valle['value']}")
        framex = valle['frame'] + offset
        fram_valle.append(framex) 
        
    return fram_valle 
                
def play_blast():
    carpeta = "/home/espiderman/Videos"
    archivos_encontrados = [f for f in os.listdir(carpeta) if f.endswith(".mkv") and f.startswith("manu")]
    if archivos_encontrados:
       for archivo in archivos_encontrados:
            os.remove(os.path.join(carpeta, archivo))

    start_frame = bpy.context.scene.frame_start
    end_frame = bpy.context.scene.frame_end

    # Configuración del directorio y nombre del archivo de salida
    output_path = f"/home/espiderman/Videos/m{start_frame}-{end_frame}_blender.mkv"
    # Configuración del renderizado
    scene = bpy.context.scene
    scene.render.image_settings.file_format = 'FFMPEG'  # Formato FFmpeg
    scene.render.ffmpeg.format = 'MKV'  # Contenedor Matroska
    scene.render.ffmpeg.codec = 'H264'  # Códec H.264
    scene.render.ffmpeg.constant_rate_factor = 'HIGH'  # Calidad alta
    scene.render.ffmpeg.ffmpeg_preset = 'GOOD'  # Preset para balance de velocidad y calidad
    scene.render.filepath = output_path  # Ruta del archivo de salida
    # Renderizar la animación
    bpy.ops.render.opengl(animation=True)  # Re       
    return output_path 
def get_pico_data(offset):
    with open("/home/espiderman/Documents/cppApps/exporDataAudio/audio_data.json", "r") as f:
        data = json.load(f)

    frames = data["frames"]

    picos = []

    for i in range(1, len(frames) - 1):
        prev_v = frames[i-1]["value"]
        curr_v = frames[i]["value"]
        next_v = frames[i+1]["value"]

        if curr_v > prev_v and curr_v > next_v:
            picos.append({
                "frame": frames[i]["frame"],
                "value": curr_v
            })

    # Imprimir picos
    fram_picos = [] 
    for pico in picos:
        #print(f"Pico en frame {pico['frame']} → value = {pico['value']}")
        framex = pico['frame']+ offset
        fram_picos.append(framex) 
    return fram_picos 
            
     
def remove_betwen(start_frame, end_frame):
    obj = bpy.data.objects[ARMATURE_NAME]
    anim_data = obj.animation_data
    bone_name = BONE_NAME

    if anim_data and anim_data.action:
        channelbag = anim_utils.action_get_channelbag_for_slot(
            anim_data.action, anim_data.action_slot
        )
        if channelbag:
            for fcurve in channelbag.fcurves:
                if (
                    fcurve.data_path == f'pose.bones["{bone_name}"].rotation_euler'
                    and fcurve.array_index == 0
                ):
                    # Recorremos los keyframes por índice en orden inverso
                    for i in range(len(fcurve.keyframe_points) - 1, -1, -1):
                        kp = fcurve.keyframe_points[i]
                        if start_frame < kp.co.x < end_frame:
                            fcurve.keyframe_points.remove(kp)
                fcurve.update()
        print("Keyframes eliminados correctamente.")
    else:
        print("No hay animación o acción asignada.")


def offset_bones_keys(offse, list_bones, range_start, range_end):
    OFFSET = offse
    obj = bpy.data.objects[ARMATURE_NAME]
    anim_data = obj.animation_data

    BONES = list_bones
    bone_paths = [f'pose.bones["{name}"]' for name in BONES]

    if anim_data and anim_data.action:
        channelbag = anim_utils.action_get_channelbag_for_slot(
            anim_data.action, anim_data.action_slot
        )
        if channelbag:
            for fcurve in channelbag.fcurves:
                if any(fcurve.data_path.startswith(path) for path in bone_paths):
                    for kp in reversed(fcurve.keyframe_points):
                        if range_start <= kp.co.x <= range_end:
                            kp.co.x += OFFSET
                            kp.handle_left.x += OFFSET
                            kp.handle_right.x += OFFSET
                    fcurve.update()


def remove_single(bone_name, rot_mode):
    obj = bpy.data.objects[ARMATURE_NAME]
    anim_data = obj.animation_data
    current_frame = bpy.context.scene.frame_current

    if anim_data and anim_data.action:
        channelbag = anim_utils.action_get_channelbag_for_slot(
            anim_data.action, anim_data.action_slot
        )
        if channelbag:
            for fcurve in channelbag.fcurves:
                if rot_mode == 1:
                    if (
                        fcurve.data_path
                        == f'pose.bones["{bone_name}"].rotation_euler'
                        and fcurve.array_index == 0
                    ):
                        for i in range(len(fcurve.keyframe_points) - 1, -1, -1):
                            kp = fcurve.keyframe_points[i]
                            if int(kp.co.x) == current_frame:
                                fcurve.keyframe_points.remove(kp)
                        fcurve.update()
                else:
                    if (
                        fcurve.data_path
                        == f'pose.bones["{bone_name}"].location'
                        and fcurve.array_index == 2
                    ):
                        for i in range(len(fcurve.keyframe_points) - 1, -1, -1):
                            kp = fcurve.keyframe_points[i]
                            if int(kp.co.x) == current_frame:
                                fcurve.keyframe_points.remove(kp)
                        fcurve.update()
            print(f"Keyframes en frame {current_frame} eliminados.")
        else:
            print("Channel bag vacío.")
    else:
        print("No hay animación o acción asignada.")


def set_audio_lip(offset, scale):
    bpy.context.scene.render.fps = 24
    with open(JSON_PATH, "r") as f:
        data = json.load(f)

    frames = data["frames"]
    armature = bpy.data.objects[ARMATURE_NAME]
    bone = armature.pose.bones[BONE_NAME]

    for entry in frames:
        frame = entry["frame"]
        value = entry["value"]
        bone.rotation_euler.x = value * scale
        bone.keyframe_insert(
            data_path="rotation_euler", index=0, frame=frame + offset
        )


def set_audio_lip_range(offset, scale, start, end):
    bpy.context.scene.render.fps = 24
    with open(JSON_PATH, "r") as f:
        data = json.load(f)

    frames = data["frames"]
    armature = bpy.data.objects[ARMATURE_NAME]
    bone = armature.pose.bones[BONE_NAME]

    for entry in frames:
        frame = entry["frame"]
        local_frame = frame + offset
        if start <= local_frame <= end:
            value = entry["value"]
            bone.rotation_euler.x = value * scale
            bone.keyframe_insert(
                data_path="rotation_euler", index=0, frame=local_frame
            )


def show_message_in_ui(message):
    bpy.context.window_manager.popup_menu(
        lambda self, context: self.layout.label(text=message),
        title="Mensaje",
        icon="INFO",
    )


valles = [1, 5]
cima = [5, 6]
twent_key = [1, 6]


def selCtrl(message):
    global valles, cima
    resultado = message[1:]
    lista = resultado.split(",")

    if lista[0] == "head_range":
        force = float(lista[1])
        scene = bpy.context.scene
        armature = bpy.data.objects[ARMATURE_NAME]
        frame_actual = bpy.context.scene.frame_current
        bone_jaw = armature.pose.bones[BONE_NAME]
        bone_head = armature.pose.bones[head_ctrl]
        rangex = twent_key[1] - twent_key[0] + 1
        for i in range(rangex):
            current_frame = twent_key[0] + i
            scene.frame_set(current_frame)
            if i == 0:
                offset_jaw = bone_jaw.rotation_euler.x
                base_pos = bone_head.rotation_euler.x
                
                v_ini_final = offset_jaw*force
                po_ini_ctrl = bone_head.rotation_euler.x
                pf = (offset_jaw*force) - (v_ini_final - po_ini_ctrl)
                
                bone_head.rotation_euler.x = pf
                bone_head.keyframe_insert(
                    data_path="rotation_euler",
                    index=0,
                    frame=current_frame
                )
            
            else: 
                offset_jaw = bone_jaw.rotation_euler.x 
                pf = (offset_jaw*force) - (v_ini_final - po_ini_ctrl)
                bone_head.rotation_euler.x  = pf
                bone_head.keyframe_insert(data_path="rotation_euler", index=0 ,frame=current_frame)
            scene.frame_set(frame_actual)

        offset_bones_keys(-1, [head_ctrl], twent_key[0] - 1, twent_key[1])
    elif lista[0] == "eye_brow_range" :
        
        force = float(lista[1])
        #el valor de la fuerza calsa por 0.05
        scene = bpy.context.scene
        armature = bpy.data.objects[ARMATURE_NAME]
        frame_actual = bpy.context.scene.frame_current
        bone_jaw =armature.pose.bones[BONE_NAME]
        bone_brow_l =armature.pose.bones[brow_ctrl_l]
        bone_brow_r =armature.pose.bones[brow_ctrl_r]
        rangex = twent_key[1]-twent_key[0] + 1
        

        for i in range(rangex):
            current_frame = twent_key[0] + i
            scene.frame_set(current_frame)
            if i == 0:
                offset_jaw = bone_jaw.rotation_euler.x
                base_pos = bone_brow_l.location.y
                
                v_ini_final = offset_jaw*force
                po_ini_ctrl = bone_brow_l.location.y
                pf = (offset_jaw*force) - (v_ini_final - po_ini_ctrl)
                
                bone_brow_l.location.y = pf
                bone_brow_l.keyframe_insert(
                    data_path="location",
                    index=1,
                    frame=current_frame
                )
                bone_brow_r.location.y = pf
                bone_brow_r.keyframe_insert(
                    data_path="location",
                    index=1,
                    frame=current_frame
                )
            
            else: 
                offset_jaw = bone_jaw.rotation_euler.x 
                pf = (offset_jaw*force) - (v_ini_final - po_ini_ctrl)
                bone_brow_l.location.y  = pf
                bone_brow_l.keyframe_insert(data_path="location", index=1 ,frame=current_frame)
                bone_brow_r.location.y  = pf
                bone_brow_r.keyframe_insert(data_path="location", index=1 ,frame=current_frame)
        
        OFFSET = 1  # mover +1 frame

        obj = bpy.data.objects[ARMATURE_NAME]
        anim_data = obj.animation_data
        

        BONES = [
            brow_ctrl_r,
            brow_ctrl_l,
        ]
        bone_paths = [
            f'pose.bones["{name}"]'
            for name in BONES
        ]

        if anim_data and anim_data.action:
            channelbag = anim_utils.action_get_channelbag_for_slot(anim_data.action, anim_data.action_slot)
            if channelbag:
                for fcurve in channelbag.fcurves:            
                    if any(fcurve.data_path.startswith(path) for path in bone_paths):
                        for kp in reversed(fcurve.keyframe_points):
                           if twent_key[0] <= kp.co.x <= twent_key[1]:
                                kp.co.x += OFFSET
                                kp.handle_left.x += OFFSET
                                kp.handle_right.x += OFFSET    
                        fcurve.update()
                        
    elif lista[0] == "eye_range" :
        force = float(lista[1])
        #el valor de la fuerza calsa por 0.05
        scene = bpy.context.scene
        armature = bpy.data.objects[ARMATURE_NAME]
        frame_actual = bpy.context.scene.frame_current
        bone_jaw =armature.pose.bones[BONE_NAME]
        bone_eye =armature.pose.bones[eye_ctrl_l]
        bone_eye_r =armature.pose.bones[eye_up_ctrl_r]
        rangex = twent_key[1]-twent_key[0] + 1

        for i in range(rangex):
            current_frame = twent_key[0] + i
            scene.frame_set(current_frame)
            if i == 0:
                offset_jaw = bone_jaw.rotation_euler.x
                base_pos = bone_eye.location.y
                
                v_ini_final = offset_jaw*force
                po_ini_ctrl = bone_eye.location.y
                pf = (offset_jaw*force) - (v_ini_final - po_ini_ctrl)
                
                bone_eye.location.y = pf
                bone_eye.keyframe_insert(
                    data_path="location",
                    index=1,
                    frame=current_frame
                )
                bone_eye_r.location.y = pf
                bone_eye_r.keyframe_insert(
                    data_path="location",
                    index=1,
                    frame=current_frame
                )
            
            else: 
                offset_jaw = bone_jaw.rotation_euler.x 
                pf = (offset_jaw*force) - (v_ini_final - po_ini_ctrl)
                bone_eye.location.y  = pf
                bone_eye.keyframe_insert(data_path="location", index=1 ,frame=current_frame)
                bone_eye_r.location.y  = pf
                bone_eye_r.keyframe_insert(data_path="location", index=1 ,frame=current_frame)



    elif lista[0] == "prev_valle": 
        frame_actual = bpy.context.scene.frame_current
        valor = max((x for x in valles if x < frame_actual), default=None)
        if valor is None:
            print("no hay valor")
        else:
            bpy.context.scene.frame_set(valor)
        
    elif lista[0] == "prev_cima": 
        frame_actual = bpy.context.scene.frame_current
        valor = max((x for x in cima if x < frame_actual), default=None)
        if valor is None:
            print("no hay valor")
        else:
            bpy.context.scene.frame_set(valor)
    elif lista[0] == "prev_corner": 
        if lista[1] == "corner" :
            armature = bpy.data.objects[ARMATURE_NAME]
            bone =armature.pose.bones["ACT-Lips_Corner.L"]
            frame_actual = bpy.context.scene.frame_current
            valuex = bone.location.z
            scalex = float(lista[2])
            bone.location.z = valuex - 0.005*scalex
            bone.keyframe_insert(data_path="location", index=2 ,frame=frame_actual)
            bone =armature.pose.bones["ACT-Lips_Corner.R"]
            bone.location.z = valuex - 0.005*scalex
            bone.keyframe_insert(data_path="location", index=2 ,frame=frame_actual)
        else :
            armature = bpy.data.objects[ARMATURE_NAME]
            frame_actual = bpy.context.scene.frame_current
            bone =armature.pose.bones[BONE_NAME]
            scalex = float(lista[2])
            valuex = bone.rotation_euler.x
            bone.rotation_euler.x = valuex - math.radians(0.5*scalex)
            bone.keyframe_insert(data_path="rotation_euler", index=0 ,frame=frame_actual)
    elif lista[0] == "prev_key": 
        bpy.ops.screen.frame_offset(delta=-1)
        
    elif lista[0] == "next_corner": 
        if lista[1] == "corner" : 
            armature = bpy.data.objects[ARMATURE_NAME]
            frame_actual = bpy.context.scene.frame_current
            bone =armature.pose.bones["ACT-Lips_Corner.L"]
            valuex = bone.location.z
            scalex = float(lista[2])
            bone.location.z = valuex + 0.005*scalex
            bone.keyframe_insert(data_path="location", index=2 ,frame=frame_actual)
            bone =armature.pose.bones["ACT-Lips_Corner.R"]
            bone.location.z = valuex + 0.005*scalex
            bone.keyframe_insert(data_path="location", index=2 ,frame=frame_actual)
        else :
            armature = bpy.data.objects[ARMATURE_NAME]
            frame_actual = bpy.context.scene.frame_current
            bone =armature.pose.bones[BONE_NAME]
            valuex = bone.rotation_euler.x
            scalex = float(lista[2])
            bone.rotation_euler.x = valuex + math.radians(0.5*scalex)
            bone.keyframe_insert(data_path="rotation_euler", index=0 ,frame=frame_actual)
    elif lista[0] == "next_valle": 
        frame_actual = bpy.context.scene.frame_current
        valor = min((x for x in valles if x > frame_actual), default=None)
        if valor is None:
            print("no hay valor")
        else:
            bpy.context.scene.frame_set(valor)
                    
    elif lista[0] == "next_cima": 
        frame_actual = bpy.context.scene.frame_current
        valor = min((x for x in cima if x > frame_actual), default=None)
        if valor is None:
            print("no hay valor")
        else:
            bpy.context.scene.frame_set(valor)
        
    elif lista[0] == "next_key": 
        bpy.ops.screen.frame_offset(delta=1)  
        
    elif lista[0] == "end_key": 
        frame_actual = bpy.context.scene.frame_current
        twent_key[1] = frame_actual 
        show_message_in_ui(f"{twent_key[0]} -- {frame_actual}") 
        
    elif lista[0] == "remove_betwen_key": 
        if lista[1] == "betewn" : 
            remove_betwen(twent_key[0],twent_key[1]) 
        elif lista[1] == "single":
            frame_actual = bpy.context.scene.frame_current
            remove_single(BONE_NAME, 1) 
        elif lista[1] == "del_corner":
            remove_single("ACT-Lips_Corner.L", 2) 
            remove_single("ACT-Lips_Corner.R", 2) 
        elif lista[1] == "corner":
            armature = bpy.data.objects[ARMATURE_NAME]
            bone =armature.pose.bones["ACT-Lips_Corner.L"]
            frame_actual = bpy.context.scene.frame_current
            valuex = bone.location.z
            bone.location.z = valuex
            bone.keyframe_insert(data_path="location", index=2 ,frame=frame_actual)
            bone =armature.pose.bones["ACT-Lips_Corner.R"]
            bone.location.z = valuex
            bone.keyframe_insert(data_path="location", index=2 ,frame=frame_actual)
    elif lista[0] == "play_anim": 
        bpy.ops.screen.animation_play()
    elif lista[0] == "show_ctrl": 
        if lista[1]  == "show_corner":
            hide_bone(["ACT-Lips_Corner.L", "ACT-Lips_Corner.R"])    
        elif lista[1] == "show_jaw" :
            hide_bone([BONE_NAME])    
        elif lista[1] == "show_head" :
            hide_bone([head_ctrl])    
        elif lista[1] == "show_up_eye" :
            hide_bone([eye_ctrl_l, eye_up_ctrl_r])    
        elif lista[1] == "show_down_eye" :
            hide_bone([eye_down_ctrl_l, eye_down_ctrl_r])    
        elif lista[1] == "show_brow" :
            hide_bone([brow_ctrl_l, brow_ctrl_r])    

    elif lista[0] == "play_blastx": 
        hide_bone(["FK-Head"])    
        if lista[1]== "full":       
            path_video =play_blast() 
        else :
            f_start = bpy.context.scene.frame_start
            f_end = bpy.context.scene.frame_end
            frame_actual = bpy.context.scene.frame_current
            bpy.context.scene.frame_start = frame_actual - 40 
            bpy.context.scene.frame_end = frame_actual + 40 
            path_video =play_blast()
            bpy.context.scene.frame_start = f_start
            bpy.context.scene.frame_end = f_end
        ruta = "/home/espiderman/Documents/blender/scripts/data_anim.json"
        with open(ruta, "r", encoding="utf-8") as f:
            datos = json.load(f)
        datos["current_video"] = path_video
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)
        

    elif lista[0] == "neutro_value": 
        if lista[1] == "jaw" :
            scene = bpy.context.scene
            armature = bpy.data.objects[ARMATURE_NAME]
            frame_actual = bpy.context.scene.frame_current
            bone =armature.pose.bones[eye_ctrl_l]
            bone_eye_dow =armature.pose.bones[eye_down_ctrl_l]
            bone_up_r =armature.pose.bones[eye_up_ctrl_r]
            bone_eye_dow_r =armature.pose.bones[eye_down_ctrl_r]
            bone_brow_l =armature.pose.bones[brow_ctrl_l]
            bone_brow_r =armature.pose.bones[brow_ctrl_r]
            
            def blink_machine(bone , bone_eye_dow,eye_mode , blink_up_eye , blink_down_eye):

                local_pos_up = bone.location.y
                scale_start = 0.3
                scale_end = 0.25
                key_start_up_value = (blink_up_eye-local_pos_up)*scale_start + local_pos_up
                bone.keyframe_insert(data_path="location", index=1 ,frame=frame_actual)
                
                def set_keyframe(frame_local , bonex , value,):
                    scene.frame_set(frame_local)
                    bonex.location.y = value
                    bonex.keyframe_insert(data_path="location", index=1 ,frame=frame_local)
                
                set_keyframe(frame_actual+2 , bone , key_start_up_value)
                            
                scene.frame_set(frame_actual+ 1)
                if eye_mode == "eyeMode":
                    bone_eye_dow.keyframe_insert(data_path="location", index=1 ,frame=frame_actual+ 1)
                    local_pos_down = bone_eye_dow.location.y
                    
                    key_start_down_value = (blink_down_eye-local_pos_down)*scale_start + local_pos_down
                    set_keyframe(frame_actual + 2, bone_eye_dow , key_start_down_value)
                    set_keyframe(frame_actual + 3, bone_eye_dow , blink_down_eye)
                    key_end_down_value = (local_pos_down - blink_down_eye)*scale_end + blink_down_eye
                    set_keyframe(frame_actual + 9, bone_eye_dow , local_pos_down)
                    set_keyframe(frame_actual + 6, bone_eye_dow , key_end_down_value)
                
                set_keyframe(frame_actual + 4, bone , blink_up_eye)
                set_keyframe(frame_actual + 11, bone , local_pos_up)
                key_end_up_value = (local_pos_up - blink_up_eye)*scale_end + blink_up_eye
                set_keyframe(frame_actual + 7, bone , key_end_up_value)
            blink_machine(bone , bone_eye_dow, "eyeMode", blink_up_eye, blink_down_eye)        
            blink_machine(bone_up_r , bone_eye_dow_r , "eyeMode", blink_up_eye, blink_down_eye)
            blink_brow_l= bone_brow_l.location.y - 0.01
            blink_machine(bone_brow_l, bone_brow_l , "browMode", blink_brow_l, blink_brow_l)
            blink_machine(bone_brow_r, bone_brow_r , "browMode", blink_brow_l, blink_brow_l)
            offset_bones_keys(1, [brow_ctrl_r,brow_ctrl_l], frame_actual , frame_actual + 11 )
            '''            
            if lista[2] == "2":
                head_bone =armature.pose.bones[head_ctrl]
                forx = float(lista[3])
                blink_head= head_bone.rotation_euler.x + forx
                blink_machine(head_bone, head_bone , "browMode", blink_head , blink_head)
                offset_bones_keys(-1, [head_ctrl], frame_actual - 1, frame_actual + 11)
            '''            
                
        else: 
            armature = bpy.data.objects[ARMATURE_NAME]
            frame_actual = bpy.context.scene.frame_current
            bone =armature.pose.bones["ACT-Lips_Corner.L"]
            valuex = bone.location.z
            bone.location.z = 0
            bone.keyframe_insert(data_path="location", index=2 ,frame=frame_actual)
            bone =armature.pose.bones["ACT-Lips_Corner.R"]
            bone.location.z = 0
            bone.keyframe_insert(data_path="location", index=2 ,frame=frame_actual)

    elif lista[0] == "offset_frame": 
        frame_actual = bpy.context.scene.frame_current
        bpy.context.scene.frame_set(frame_actual- 40)

    elif lista[0] == "start_key":
        frame_actual = bpy.context.scene.frame_current
        twent_key[0] = frame_actual 
        show_message_in_ui(str(frame_actual)) 
       
    elif lista[0] == "switch":
        if lista[1] :
            switch_rig_animation(lista[1])       
            
message_queue = queue.Queue()

def process_queue():
    # Procesa los mensajes en la cola y los muestra en la UI de Blender
    while not message_queue.empty():
        message = message_queue.get()
        if message[0]=="_":
            show_message_in_ui(message)
        else:    
            selCtrl(message)
    # Volver a llamar después de un intervalo corto
    return 0.1



def start_server():
    HOST = '127.0.0.1'
    PORT = 7002
    print("Iniciando servidor...")
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # 🔑 CLAVE PARA PODER REINICIAR
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        server.bind((HOST, PORT))
        server.listen(5)
    except Exception as e:
        message_queue.put(f"_Error al iniciar el servidor: {e}")
        return
    while True:
        try:
            client_socket, addr = server.accept()
            message = client_socket.recv(1024).decode('utf-8')
            if message == "cerrar":
                message_queue.put("_Se recibió el mensaje 'cerrar'. Cerrando servidor...")
                client_socket.close()
                server.close()
                break
                    
            else:
                message_queue.put(f"{message}")
                
            client_socket.close()
        except Exception as e:
            message_queue.put(f"_Error en el servidor: {e}")
            break

def go_server():
    server_thread = threading.Thread(target=start_server)
    server_thread.daemon = True
    server_thread.start()
    bpy.app.timers.register(process_queue)


# -------- Operador --------
class boton_server(bpy.types.Operator):
    bl_idname = "wm.boton_server_id"
    bl_label = "Presióname"

    def execute(self, context):
        go_server() 
        return {'FINISHED'}


# -------- Panel --------
class ventana_ejemplo(bpy.types.Panel):
    bl_label = "Mi ventana"
    bl_idname = "PANEL_EJEMPLO"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Ejemplo"

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        layout.label(text="Hola desde Blender")
        layout.operator("wm.boton_server_id")


# -------- Registro --------
def register():
    bpy.utils.register_class(boton_server)
    bpy.utils.register_class(ventana_ejemplo)


def unregister():
   
    bpy.utils.unregister_class(ventana_ejemplo)
    bpy.utils.unregister_class(boton_server)


if __name__ == "__main__":
    register()
