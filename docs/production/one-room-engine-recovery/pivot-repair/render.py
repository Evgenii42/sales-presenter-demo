"""One granted native MRQ render of the bound S3 Level Sequence."""
import hashlib
import json
import traceback
from datetime import datetime, timezone
from pathlib import Path
import unreal as ue

native = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).parent
assert (native/'Project/CoatHook.uproject').is_file()
build = json.loads((native/'run/verified-packages.json').read_text('utf8'))
rig = json.loads((native/'rig/bindings.json').read_text('utf8'))
output = native / 'run/frames'
output.mkdir(exist_ok=True)
def write(name,data):
    with (output/name).open('x',encoding='utf8') as fp:
        json.dump(data,fp,ensure_ascii=False,indent=2)
def finish(executor,success):
    try:
        frames = sorted(output.glob('*.png'))
        write('native-receipt.json',dict(callback_success=bool(success),finished_utc=datetime.now(timezone.utc).isoformat(),
            executor='MoviePipelinePIEExecutor',engine=ue.SystemLibrary.get_engine_version(),
            sequence=sequence.get_path_name(),level=level_path,frame_count=len(frames),output_resolution=[1920,1080],fps=25,
            sequence_start=sequence.get_playback_start(),sequence_end_exclusive=sequence.get_playback_end(),
            rig_sha256=hashlib.sha256((native/'rig/bindings.json').read_bytes()).hexdigest(),
            files=[f.name for f in frames]))
    finally:
        ue.EditorPythonScripting.set_keep_python_script_alive(False)
try:
    assert not list(output.glob('*.png')) and not (output/'native-receipt.json').exists()
    ue.EditorPythonScripting.set_keep_python_script_alive(True)
    level_path='/Game/CoatHookS3Close/Hall'
    sequence_path='/Game/CoatHookS3Close/CoatHook'
    for relative,expected in build['saved_packages'].items():
        assert hashlib.sha256((native/'Project'/relative).read_bytes()).hexdigest()==expected, relative
    assert ue.get_editor_subsystem(ue.LevelEditorSubsystem).load_level(level_path)
    sequence=ue.EditorAssetLibrary.load_asset(sequence_path)
    assert sequence.get_playback_start()==0 and sequence.get_playback_end()==61
    sprites=[a for a in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors() if isinstance(a,ue.PaperSpriteActor)]
    assert len(sprites)==9
    for actor in sprites:
        comp=actor.get_component_by_class(ue.PaperSpriteComponent)
        assert comp.get_sprite() and comp.get_sprite().get_editor_property('source_texture') and comp.get_material(0)
    expected = {p['id']:p for p in rig['parts']}
    assert set(a.get_actor_label() for a in sprites)==set(expected)
    assert len(sequence.get_bindings())==10
    rate=sequence.get_display_rate()
    assert (rate.numerator,rate.denominator)==(25,1)
    cameras=[a for a in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
             if isinstance(a,ue.CameraActor) and abs(a.get_actor_location().x+386)<0.01
             and abs(a.get_actor_location().y-2200)<0.01 and abs(a.get_actor_location().z-128.5)<0.01]
    assert len(cameras)==1
    assert abs(cameras[0].get_component_by_class(ue.CameraComponent).get_editor_property('ortho_width')-900)<0.01
    measured = {}
    for actor in sprites:
        name=actor.get_actor_label()
        sprite=actor.get_component_by_class(ue.PaperSpriteComponent).get_sprite()
        assert sprite.get_path_name()==f'/Game/CoatHookS3Close/Parts/{name}/Frames/{name}.{name}'
        pivot=sprite.get_editor_property('custom_pivot_point')
        px,py=expected[name]['pivot_px']
        snap = sprite.get_editor_property('snap_pivot_to_pixel_grid')
        measured[name] = dict(actual=[pivot.x,pivot.y],expected=[px,py],snap=bool(snap))
    write('reloaded-pivots.json', measured)
    assert measured['plate']['snap'] is False
    for measurement in measured.values():
        pivot = ue.Vector2D(*measurement['actual'])
        px,py = measurement['expected']
        assert abs(pivot.x-px)<0.01 and abs(pivot.y-py)<0.01
    with (native/'run/reload.json').open('x',encoding='utf8') as fp:
        json.dump(dict(sequence=sequence.get_path_name(),level=level_path,actors=sorted(expected),
                       saved_packages_verified=len(build['saved_packages']),frames=61,fps=25,
                       camera_width=900,render_started=False),fp,indent=2)
    write('mrq-dispatch.json',dict(sequence=sequence.get_path_name(),frames=61,fps=25))
    queue=ue.MoviePipelineQueue()
    job=queue.allocate_new_job(ue.MoviePipelineExecutorJob)
    job.map=ue.SoftObjectPath(level_path+'.Hall')
    job.sequence=ue.SoftObjectPath(sequence.get_path_name())
    job.job_name='S3_editor_coat_hook'
    config=job.get_configuration()
    settings=config.find_or_add_setting_by_class(ue.MoviePipelineOutputSetting)
    settings.output_directory=ue.DirectoryPath(output.as_posix())
    settings.output_resolution=ue.IntPoint(1920,1080)
    settings.file_name_format='{frame_number}'
    settings.zero_pad_frame_numbers=4
    settings.use_custom_frame_rate=True
    settings.output_frame_rate=ue.FrameRate(25,1)
    settings.flush_disk_writes_per_shot=True
    config.find_or_add_setting_by_class(ue.MoviePipelineImageSequenceOutput_PNG)
    config.find_or_add_setting_by_class(ue.MoviePipelineDeferredPassBase)
    aa=config.find_or_add_setting_by_class(ue.MoviePipelineAntiAliasingSetting)
    aa.override_anti_aliasing=True
    aa.anti_aliasing_method=ue.AntiAliasingMethod.AAM_NONE
    aa.spatial_sample_count=1
    aa.temporal_sample_count=1
    executor=ue.MoviePipelinePIEExecutor()
    executor.on_executor_finished_delegate.add_callable_unique(finish)
    ue.get_editor_subsystem(ue.MoviePipelineQueueSubsystem).render_queue_instance_with_executor_instance(queue,executor)
except Exception:
    write('render-error.json',dict(error=traceback.format_exc()))
    ue.EditorPythonScripting.set_keep_python_script_alive(False)

