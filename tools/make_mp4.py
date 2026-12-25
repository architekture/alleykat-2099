"""Turns a recording into an MP4. blender -b --factory-startup -P tools/make_mp4.py -- in.avi out.mp4 HIGH|LOW   (see tools/record.sh)"""
import sys
import bpy

src, out, quality = sys.argv[sys.argv.index("--") + 1:][:3]
s = bpy.context.scene
strips = s.sequence_editor_create().strips
video = strips.new_movie("video", src, 1, 1)
strips.new_sound("sound", src, 2, 1)
s.frame_start, s.frame_end = 1, int(video.frame_duration)
s.view_settings.view_transform = "Standard"       # colours exactly as the game drew them
r = s.render
r.fps, r.fps_base = 60, 1
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"
f = r.ffmpeg
f.format, f.codec, f.constant_rate_factor, f.gopsize = "MPEG4", "H264", quality, 60
f.audio_codec, f.audio_bitrate = "AAC", 256
r.filepath = out
bpy.ops.render.render(animation=True)
print("FRAMES", s.frame_end)
