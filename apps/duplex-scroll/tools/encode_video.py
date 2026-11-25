"""Codificar uma sequência de PNG em MP4 (H.264) com o FFmpeg embutido no Blender.

Evita instalar o ffmpeg. Não abre nem altera nenhum .blend do projeto.

    blender -b --factory-startup -noaudio --python tools/encode_video.py -- frames_dir out.mp4 [fps]
"""
import os
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
frames_dir, out = argv[0], argv[1]
fps = int(argv[2]) if len(argv) > 2 else 30

files = sorted(f for f in os.listdir(frames_dir) if f.lower().endswith(".png"))
if not files:
    raise SystemExit(f"sem PNG em {frames_dir}")

scene = bpy.context.scene
first = bpy.data.images.load(os.path.join(frames_dir, files[0]))
w, h = first.size
scene.render.resolution_x, scene.render.resolution_y = w, h
scene.render.resolution_percentage = 100
scene.render.fps = fps
scene.frame_start = 1
scene.frame_end = len(files)

seq = scene.sequence_editor_create()
strips = seq.strips if hasattr(seq, "strips") else seq.sequences
strip = strips.new_image(name="frames", filepath=os.path.join(frames_dir, files[0]), channel=1, frame_start=1)
for f in files[1:]:
    strip.elements.append(f)

if hasattr(scene.render.image_settings, "media_type"):  # Blender 5.x separa imagem/vídeo
    scene.render.image_settings.media_type = "VIDEO"
scene.render.image_settings.file_format = "FFMPEG"
ff = scene.render.ffmpeg
ff.format = "MPEG4"
ff.codec = "H264"
ff.constant_rate_factor = "HIGH"
ff.ffmpeg_preset = "GOOD"
ff.gopsize = fps
scene.render.use_sequencer = True
scene.view_settings.view_transform = "Standard"
scene.render.filepath = out
bpy.ops.render.render(animation=True)
print(f"[encode] {out}: {len(files)} frames, {w}x{h} @ {fps} fps")
