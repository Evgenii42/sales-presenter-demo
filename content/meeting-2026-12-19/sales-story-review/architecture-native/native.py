from pathlib import Path
import unreal as u,json
P=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
design=json.loads((P/'design.json').read_text('utf8'));library=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
levels=u.get_editor_subsystem(u.LevelEditorSubsystem);world=u.get_editor_subsystem(u.EditorActorSubsystem)
def sprite(n):
 path='/Game/Art/'+n+'/Frames/'+n
 if not library.does_asset_exist(path):
  t=u.AssetImportTask();t.filename=str(P/'art'/(n+'.paper2dsprites'));t.destination_path='/Game/Art/'+n;t.automated=True;t.save=True;tools.import_asset_tasks([t])
 s=library.load_asset(path);assert s,n
 g=s.get_editor_property('render_geometry');g.set_editor_property('geometry_type',u.SpritePolygonMode.SOURCE_BOUNDING_BOX);s.set_editor_property('render_geometry',g);library.save_loaded_asset(s,False)
 return s
sprites={n:sprite(n) for n in design['assets']}
export={}
for film,shots in design['films'].items():
 name=film.title();mp='/Game/Film/'+name
 if library.does_asset_exist(mp):levels.load_level(mp)
 else:assert levels.new_level(mp)
 for actor in world.get_all_level_actors():
  if actor.get_actor_label().startswith('Shot_'):world.destroy_actor(actor)
 sqpath='/Game/Film/'+name+'Cut'
 seq=library.load_asset(sqpath) if library.does_asset_exist(sqpath) else tools.create_asset(name+'Cut','/Game/Film',u.LevelSequence,u.LevelSequenceFactoryNew())
 for track in seq.get_tracks():seq.remove_track(track)
 for b in seq.get_bindings():b.remove()
 end=shots[-1]['end'];seq.set_display_rate(u.FrameRate(25,1));seq.set_playback_start(0);seq.set_playback_end(end)
 turn=u.Rotator(roll=0,pitch=0,yaw=-90)
 cam=world.spawn_actor_from_class(u.CameraActor,u.Vector(0,2000,0),turn);cam.set_actor_label('Shot_Camera')
 lens=cam.get_component_by_class(u.CameraComponent);lens.set_editor_property('projection_mode',u.CameraProjectionMode.ORTHOGRAPHIC);lens.set_editor_property('ortho_width',1920);lens.set_editor_property('aspect_ratio',16/9)
 bind=seq.add_possessable(cam);cut=seq.add_track(u.MovieSceneCameraCutTrack).add_section();cut.set_camera_binding_id(seq.get_portable_binding_id(seq,bind));cut.set_range(0,end)
 export[film]=[]
 for si,shot in enumerate(shots):
  a,b=shot['start'],shot['end'];out=dict(start=a,end=b,title=shot['title'],layers=[]);export[film].append(out)
  for li,item in enumerate(shot['layers']):
   n=item['asset'];pivot=design['assets'][n];s=sprites[n];ppu=s.get_editor_property('pixels_per_unreal_unit')
   actor=world.spawn_actor_from_class(u.PaperSpriteActor,u.Vector(0,li*2,0));actor.set_actor_label('Shot_%02d_%02d_%s'%(si,li,n))
   comp=actor.get_component_by_class(u.PaperSpriteComponent);comp.set_mobility(u.ComponentMobility.MOVABLE);comp.set_sprite(s)
   actor.set_actor_scale3d(u.Vector(0,0,0))
   binding=seq.add_possessable(actor);section=binding.add_track(u.MovieScene3DTransformTrack).add_section();section.set_range(0,end);ch=section.get_all_channels()
   for i,v in enumerate([0,li*2,0,0,0,0,0,0,0]):ch[i].set_default(v)
   keys=[(a+k,pivot[0]+dx-960,540-pivot[1]-dy,sz*ppu) for k,dx,dy,sz in item['keys']]
   if a:keys.insert(0,(a-1,keys[0][1],keys[0][2],0))
   last=keys[-1]
   if last[0]<b-1:keys.append((b-1,*last[1:]))
   if b<end:keys.append((b,*keys[-1][1:3],0))
   for k,x,z,sz in keys:
    for index,value in [(0,x),(2,z),(6,sz),(7,sz),(8,sz)]:
     ch[index].add_key(u.FrameNumber(k),float(value),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
   # Read actual channel times and values back from Sequencer.
   rows=[]
   for x,z,sz in zip(ch[0].get_keys(),ch[2].get_keys(),ch[6].get_keys()):
    k=x.get_time().frame_number.value
    if a<=k<b:rows.append([k-a,x.get_value()+960-pivot[0],540-z.get_value()-pivot[1],sz.get_value()/ppu])
   assert len(rows)>=2,(n,rows)
   out['layers'].append(dict(asset=n,keys=rows,z=li))
 player=world.spawn_actor_from_class(u.LevelSequenceActor,u.Vector(0,0,0))
 player.set_actor_label('Shot_Playback')
 player.set_sequence(seq)
 settings=player.get_editor_property('playback_settings')
 settings.set_editor_property('auto_play',True)
 player.set_editor_property('playback_settings',settings)
 cam.set_editor_property('auto_activate_for_player',u.AutoReceiveInput.PLAYER0)
 u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(u.Vector(0,2000,0),turn)
 assert library.save_loaded_asset(seq,False);assert levels.save_current_level()
(P/'sequencer-export.json').write_text(json.dumps(export,ensure_ascii=False),'utf8')
u.log('SAMOLET_SEQUENCE_VERIFIED')
