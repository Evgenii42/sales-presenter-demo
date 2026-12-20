"""Run in the isolated CoatHook Unreal editor only after a managed release."""
import hashlib
import json
from pathlib import Path
import unreal as ue

project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
rig_root = project.parent / 'rig'
rig = json.loads((rig_root / 'bindings.json').read_text('utf-8'))
assert rig['fps'] == 25 and rig['frames'] == 61
assert rig['packet_sha256'] == '3ded2448978374fb07619dc791197860f293a6a252e3e0a4cad2ee2a88424c00'
assert rig['key_sha256'] == '58822f758c090b9f42a93f82597d7f4532fe6a8a6e5a6b59e568ff76c3b39811'
asset_lib = ue.EditorAssetLibrary
asset_tools = ue.AssetToolsHelpers.get_asset_tools()
levels = ue.get_editor_subsystem(ue.LevelEditorSubsystem)
actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
folder = '/Game/CoatHookS3Close'
assert not asset_lib.does_directory_exist(folder), 'Existing proof assets require reconciliation'
parts = rig['parts']
ids = [part['id'] for part in parts]
assert len(ids) == len(set(ids)) and set(('plate','hook_lip','loop','coat','forearm','cuff_front','hand_grip','hand_parted','hand_open')) <= set(ids)
for part in parts:
    assert part['id'].isascii() and part['id'].isidentifier()
    for ext in ('png','paper2dsprites'):
        path = rig_root / (part['id'] + '.' + ext)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == part['sha256'][ext]
    assert part['keys'][0][0] == 0 and part['keys'][-1][0] == 60
    assert all(len(key) == 10 for key in part['keys'])
    assert all(0 <= a[0] < b[0] <= 60 for a,b in zip(part['keys'],part['keys'][1:]))
    if part['id'] in ('plate','hook_lip'):
        assert all(key[1:] == part['keys'][0][1:] for key in part['keys'])
assert levels.new_level(folder + '/Hall')
seq = asset_tools.create_asset('CoatHook',folder,ue.LevelSequence,ue.LevelSequenceFactoryNew())
seq.set_display_rate(ue.FrameRate(25,1))
seq.set_playback_start(0)
seq.set_playback_end(61)
for part in parts:
    name = part['id']
    dest = folder + '/Parts/' + name
    for ext,sub in [('png','/MasterTextures'),('paper2dsprites','')]:
        task = ue.AssetImportTask()
        task.filename = (rig_root / (name + '.' + ext)).as_posix()
        task.destination_path = dest + sub
        task.automated = True
        task.save = True
        if ext == 'png':
            task.factory = ue.TextureFactory()
        asset_tools.import_asset_tasks([task])
    sprite = asset_lib.load_asset(dest + '/Frames/' + name)
    tex = asset_lib.load_asset(dest + '/MasterTextures/' + name)
    assert sprite and tex
    sprite.set_editor_property('source_texture',tex)
    sprite.set_editor_property('pixels_per_unreal_unit',1.0)
    sprite.set_editor_property('pivot_mode',ue.SpritePivotMode.CUSTOM)
    sprite.set_editor_property('custom_pivot_point',ue.Vector2D(*part['pivot_px']))
    geo = sprite.get_editor_property('render_geometry')
    geo.set_editor_property('geometry_type',ue.SpritePolygonMode.SOURCE_BOUNDING_BOX)
    sprite.set_editor_property('render_geometry',geo)
    assert asset_lib.save_loaded_asset(sprite,False)
    actor = actors.spawn_actor_from_class(ue.PaperSpriteActor,ue.Vector())
    actor.set_actor_label(name)
    component = actor.get_component_by_class(ue.PaperSpriteComponent)
    component.set_mobility(ue.ComponentMobility.MOVABLE)
    component.set_sprite(sprite)
    binding = seq.add_possessable(actor)
    start, end = part['visible_frames']
    if (start,end) != (0,61):
        visibility = binding.add_track(ue.MovieSceneVisibilityTrack).add_section()
        visibility.set_range(0,61)
        channel = visibility.get_all_channels()[0]
        channel.add_key(ue.FrameNumber(0),start == 0)
        if start > 0:
            channel.add_key(ue.FrameNumber(start),True)
        if end < 61:
            channel.add_key(ue.FrameNumber(end),False)
    section = binding.add_track(ue.MovieScene3DTransformTrack).add_section()
    section.set_range(0,61)
    channels = section.get_all_channels()
    assert len(channels) >= 9
    for frame,*values in part['keys']:
        for channel,value in zip(channels,values):
            channel.add_key(ue.FrameNumber(frame),float(value),interpolation=ue.MovieSceneKeyInterpolation.LINEAR)
cam = actors.spawn_actor_from_class(ue.CameraActor,ue.Vector(-386,2200,128.5),ue.Rotator(yaw=-90))
cc = cam.get_component_by_class(ue.CameraComponent)
cc.set_editor_property('projection_mode',ue.CameraProjectionMode.ORTHOGRAPHIC)
cc.set_editor_property('ortho_width',900.0)
cc.set_editor_property('aspect_ratio',16/9)
binding = seq.add_possessable(cam)
cut = seq.add_track(ue.MovieSceneCameraCutTrack).add_section()
cut.set_camera_binding_id(seq.get_portable_binding_id(seq,binding))
cut.set_range(0,61)
assert asset_lib.save_directory(folder,False,True) and asset_lib.save_loaded_asset(seq,False) and levels.save_current_level()
saved = project / 'Content/CoatHookS3Close'
assets = {f.relative_to(project).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
          for f in sorted(saved.rglob('*')) if f.suffix in ('.umap','.uasset','.ubulk','.uexp')}
assert 'Content/CoatHookS3Close/Hall.umap' in assets
assert 'Content/CoatHookS3Close/CoatHook.uasset' in assets
receipt = project.parent / 'run/build.json'
with receipt.open('x',encoding='utf8') as out:
    json.dump(dict(sequence=seq.get_path_name(),actors=ids,saved_packages=assets,rig_sha256=hashlib.sha256((rig_root/"bindings.json").read_bytes()).hexdigest(),frames=61,fps=25,render_started=False),out,indent=2)

