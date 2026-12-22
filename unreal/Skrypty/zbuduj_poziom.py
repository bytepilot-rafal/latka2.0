"""Składa Nocny Serock w edytorze Unreala. Sprawdzone w Unrealu 5.9.0. Można uruchamiać wielokrotnie: usuwa tylko własne aktory.
Edytor: Tools > Execute Python Script. Źródła w ../Zrodla są w metrach, układ Blendera: X w bok, Y wzdłuż ulicy, Z w górę."""
import json, os, random, unreal as ue
SRC = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Zrodla'); DST = '/Game/Serock'
AT, EA, ME = ue.AssetToolsHelpers.get_asset_tools(), ue.EditorAssetLibrary, ue.MaterialEditingLibrary
ACT, LVL = ue.get_editor_subsystem(ue.EditorActorSubsystem), ue.get_editor_subsystem(ue.LevelEditorSubsystem)

# Ponowne uruchomienie: new_level nie nadpisuje istniejącego poziomu i zostawia otwarty poprzedni, więc wczytujemy go i usuwamy tylko aktory z naszym znacznikiem.
LEVEL, TAG = DST + '/Nocny_Serock', 'zbuduj_poziom'
def open_level():
    if not EA.does_asset_exist(LEVEL):
        if not LVL.new_level(LEVEL): raise RuntimeError(f'nie udało się utworzyć poziomu {LEVEL}')
    elif not LVL.load_level(LEVEL): raise RuntimeError(f'nie udało się wczytać poziomu {LEVEL}')
    now = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]
    if now != LEVEL: raise RuntimeError(f'otwarty jest {now} zamiast {LEVEL}')
    old = [a for a in ACT.get_all_level_actors() if a.actor_has_tag(TAG)]
    if old and not ACT.destroy_actors(old): raise RuntimeError('nie udało się usunąć aktorów z poprzedniego uruchomienia')
    ue.log(f'{LEVEL}: usunięto {len(old)} starych aktorów')
def spawn(cls, at):
    a = ACT.spawn_actor_from_class(cls, at); a.tags = [TAG]; return a
open_level()

def load(name):
    t = ue.AssetImportTask(); t.filename = os.path.join(SRC, name); t.destination_path = DST + '/' + name.split('.')[0]; t.automated = t.replace_existing = t.save = True
    AT.import_asset_tasks([t]); return [EA.load_asset(p) for p in EA.list_assets(t.destination_path, recursive=True)]
def tex(name, kind):
    t = next(a for a in load(name + '.png') if isinstance(a, ue.Texture2D)); t.set_editor_property('srgb', kind == 'c')
    if kind != 'c': t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_NORMALMAP if kind == 'n' else ue.TextureCompressionSettings.TC_MASKS)
    if kind == 'n': t.set_editor_property('flip_green_channel', True)       # źródła są w układzie OpenGL
    EA.save_loaded_asset(t); return t

def material(name, lit=True):
    p = f'{DST}/Materialy/M_{name}'
    if EA.does_asset_exist(p): EA.delete_asset(p)
    m = AT.create_asset('M_' + name, DST + '/Materialy', ue.Material, ue.MaterialFactoryNew())
    if not lit: m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    return m
def node(m, cls, x, y, **kw):
    e = ME.create_material_expression(m, cls, x, y)
    for k, v in kw.items(): e.set_editor_property(k, v)
    return e
def link(a, ao, b, bo):
    if not ME.connect_material_expressions(a, ao, b, bo): raise RuntimeError(f'połączenie {ao} -> {bo}')
def out(m, e, name, prop):
    if not ME.connect_material_property(e, name, prop): raise RuntimeError(f'{m.get_name()}: połączenie {name} -> {prop}')
def done(m): ME.recompile_material(m); EA.save_loaded_asset(m); return m
P, X = ue.MaterialProperty, ue
# kod HLSL jest w materialy.hlsl, w sekcjach //@ NAZWA
HL = {k.split('\n', 1)[0].strip(): k.split('\n', 1)[1] for k in open(os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Skrypty', 'materialy.hlsl'), encoding='utf-8').read().split('//@ ')[1:]}
ST = ue.MaterialSamplerType
def source(m, name, y, texs):
    if name in texs:
        t, st, sampled = texs[name]
        return node(m, X.MaterialExpressionTextureSample if sampled else X.MaterialExpressionTextureObject, -900, y, texture=t, sampler_type=st), {'R': 'R'}.get(name, 'RGB') if sampled else ''
    if name in ('VC', 'VA'): return node(m, X.MaterialExpressionVertexColor, -900, y), '' if name == 'VC' else 'A'
    if name.startswith('UV'): return node(m, X.MaterialExpressionTextureCoordinate, -900, y, coordinate_index=int(name[2])), ''
    return node(m, {'WP': X.MaterialExpressionWorldPosition, 'Cam': X.MaterialExpressionCameraPositionWS, 'VN': X.MaterialExpressionVertexNormalWS, 'T': X.MaterialExpressionTime, 'RND': X.MaterialExpressionPerInstanceRandom}[name], -900, y), ''
def custom(m, section, inputs, texs={}, defines={}, outs=()):
    F3, F1 = ue.CustomMaterialOutputType.CMOT_FLOAT3, ue.CustomMaterialOutputType.CMOT_FLOAT1; ins = []
    for n in inputs: i = ue.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
    extra = []
    for n, k in outs: o = ue.CustomOutput(); o.set_editor_property('output_name', n); o.set_editor_property('output_type', F3 if k == 3 else F1); extra.append(o)
    c = node(m, X.MaterialExpressionCustom, -400, 0, code=HL[section], preamble=HL['WSPOLNE'], output_type=F3, description=section, inputs=ins, additional_outputs=extra)
    if defines:
        ds = []
        for k, v in defines.items(): d = ue.CustomDefine(); d.set_editor_property('define_name', k); d.set_editor_property('define_value', str(v)); ds.append(d)
        c.set_editor_property('additional_defines', ds)
    for i, n in enumerate(inputs): e, o = source(m, n, i * 220, texs); link(e, o, c, n)
    return c
COL, NRM, MSK = ST.SAMPLERTYPE_COLOR, ST.SAMPLERTYPE_NORMAL, ST.SAMPLERTYPE_MASKS
def surface(name, road=None):
    m = material(name); tx = dict(C=(tex(name + '_c', 'c'), COL, True), R=(tex(name + '_r', 'r'), MSK, True), N=(tex(name + '_n', 'n'), NRM, True))
    if road is None: c = custom(m, 'SCIANA', ['C', 'R', 'N', 'WP', 'VN', 'VC'], tx, outs=(('Rough', 1), ('Norm', 3)))
    else: c = custom(m, 'JEZDNIA', ['C', 'N', 'Pud', 'WP', 'VN', 'Cam', 'VC', 'T'], dict(tx, Pud=(PUD, MSK, False)), dict(PAVE=float(road), BUMP=1. if road else .7), (('Rough', 1), ('Norm', 3)))
    out(m, c, 'return', P.MP_BASE_COLOR); out(m, c, 'Rough', P.MP_ROUGHNESS); out(m, c, 'Norm', P.MP_NORMAL); return done(m)
def emissive(name, section, inputs, texs={}):
    m = material(name, False); out(m, custom(m, section, inputs, texs), '', P.MP_EMISSIVE_COLOR); return done(m)
def glass():                    # wnętrza świecą, a odbicia ulicy liczy Lumen na czarnej, gładkiej tafli
    m = material('glass'); c = custom(m, 'SZYBA', ['WP', 'Cam', 'VN', 'UV0', 'UV1', 'VC', 'VA', 'Rooms'], dict(Rooms=(tex('rooms', 'c'), COL, False))); out(m, c, '', P.MP_EMISSIVE_COLOR)
    for v, y, p in ((0, 500, P.MP_BASE_COLOR), (.05, 650, P.MP_ROUGHNESS)): out(m, node(m, X.MaterialExpressionConstant, -400, y, r=v), '', p)
    return done(m)
def plain(name, rough, metal):  # kolor wierzchołków z sRGB na liniowy
    m = material(name); v = node(m, X.MaterialExpressionVertexColor, -900, 0); g = node(m, X.MaterialExpressionPower, -600, 0, const_exponent=2.2); link(v, '', g, 'Base'); out(m, g, '', P.MP_BASE_COLOR)
    for v, y, p in ((rough, 250, P.MP_ROUGHNESS), (metal, 400, P.MP_METALLIC)): out(m, node(m, X.MaterialExpressionConstant, -600, y, r=v), '', p)
    return done(m)
def rain():
    m = material('deszcz', False); m.set_editor_property('blend_mode', ue.BlendMode.BLEND_ADDITIVE); m.set_editor_property('enable_responsive_aa', True); m.set_editor_property('used_with_instanced_static_meshes', True)
    out(m, custom(m, 'DESZCZ', ['T', 'RND']), '', P.MP_WORLD_POSITION_OFFSET); out(m, node(m, X.MaterialExpressionConstant3Vector, -400, 400, constant=ue.LinearColor(.30, .33, .42, 1)), '', P.MP_EMISSIVE_COLOR)
    out(m, node(m, X.MaterialExpressionConstant, -400, 600, r=.17), '', P.MP_OPACITY); return done(m)
def sky():
    m = material('niebo', False); m.set_editor_property('two_sided', True); m.set_editor_property('is_sky', True); out(m, custom(m, 'NIEBO', ['WP', 'Cam', 'T']), '', P.MP_EMISSIVE_COLOR); return done(m)

PUD = tex('puddle', 'r')
MAT = dict(asphalt=surface('asphalt', 0), paving=surface('paving', 1), plaster=surface('plaster'), brick=surface('brick'), metal=surface('metal'), glass=glass(),
    sign=emissive('sign', 'SZYLD', ['UV0', 'VC', 'T', 'Tex'], dict(Tex=(tex('signs', 'c'), COL, False))), glow=emissive('glow', 'NEON', ['WP', 'Cam', 'VN', 'VC', 'VA']), tower=emissive('tower', 'WIEZOWIEC', ['VN', 'VC', 'UV0']))
MAT.update({'r_' + k: plain('r_' + k, *v) for k, v in dict(paint=(.15, 0), chrome=(.18, 1), rubber=(.65, 0), leather=(.4, 0), fur=(.85, 0), cloth=(.9, 0)).items()}, r_glow=emissive('r_glow', 'NEON_MOTORU', ['VC']))
RAIN, SKY = rain(), sky()

def mesh(name):                 # import włącza Nanite, a wtedy zrzuty i Lumen używają mocno uproszczonej siatki zastępczej
    a = next(a for a in load(name + '.glb') if isinstance(a, ue.StaticMesh)); n = a.get_editor_property('nanite_settings'); n.set_editor_property('enabled', False); a.set_editor_property('nanite_settings', n); EA.save_loaded_asset(a); return a
# znacznik leży w Blenderze w (10, 20, 30) m: z jego położenia odczytujemy układ osi i skalę po imporcie
b = mesh('znacznik').get_bounds().origin; q = [b.x, b.y, b.z]; AX = []
for want in (10, 20, 30): i = min(range(3), key=lambda k: abs(abs(q[k]) / max(map(abs, q)) * 30 - want)); AX.append((i, q[i] / want))
def vec(p, scale=True):
    o = [0, 0, 0]
    for k, (i, s) in enumerate(AX): o[i] = p[k] * (s if scale else (1 if s > 0 else -1))
    return ue.Vector(*o)
def put(name, at=(0, 0, 0)):
    a = spawn(ue.StaticMeshActor, vec(at)); a.set_actor_label(name); c = a.static_mesh_component; c.set_static_mesh(mesh(name))   # spawn_actor_from_object nie działa bez okna edytora
    for s in c.get_material_slot_names():
        k = next((k for k in sorted(MAT, key=len, reverse=True) if k in str(s)), None)
        if k: c.set_material_by_name(s, MAT[k])
        else: ue.log_warning(f'brak materiału dla {s}')
    return a
# moc z Blendera w watach odpowiada wprost lumenom, bo emisja materiałów jest w tej samej skali co w web/, a ekspozycja wynosi 1.
# specular_scale 0: w odbiciach widać same szyldy i neony, tak jak w wypalonym świetle.
GAIN = .8
put('ulica'); put('latka', (0, 22, 0))
for l in json.load(open(os.path.join(SRC, 'swiatla.json'))):
    cls = ue.RectLight if l['d'] else ue.PointLight; a = spawn(cls, vec(l['p'])); c = a.light_component; c.set_mobility(ue.ComponentMobility.MOVABLE)
    if l['d']:
        # source_width leży na lokalnej osi Y: dla neonów to kierunek rurki (axis), bez axis Y jest poziome
        x = vec(l['d'], False); a.set_actor_rotation(ue.MathLibrary.make_rot_from_yx(vec(l['axis'], False), x) if l['axis'] else ue.MathLibrary.make_rot_from_x(x), False)
        c.set_editor_property('source_width', l['sx'] * 100); c.set_editor_property('source_height', l['sy'] * 100)
    elif l['axis']:          # krzyż kościoła: punktowe światło rurkowe, source_length biegnie po lokalnej osi Z
        a.set_actor_rotation(ue.MathLibrary.make_rot_from_z(vec(l['axis'], False)), False); c.set_editor_property('source_length', l['sx'] * 100); c.set_editor_property('source_radius', l['sy'] * 50)
    c.set_light_color(ue.LinearColor(*l['rgb'], 1)); c.set_editor_property('intensity_units', ue.LightUnits.LUMENS); c.set_editor_property('intensity', l['w'] * GAIN); c.set_editor_property('specular_scale', 0); c.set_editor_property('attenuation_radius', 1800); c.set_cast_shadows(l['w'] > 60)
sky = spawn(ue.SkyLight, ue.Vector(0, 0, 500)); sky.light_component.set_mobility(ue.ComponentMobility.MOVABLE); sky.light_component.set_editor_property('intensity', .15)
f = spawn(ue.ExponentialHeightFog, ue.Vector(0, 0, 0)).component; f.set_editor_property('fog_density', .008); f.set_editor_property('fog_cutoff_distance', 100000); f.set_editor_property('enable_volumetric_fog', True); f.set_editor_property('volumetric_fog_albedo', ue.Color(r=60, g=60, b=70, a=255)); f.set_editor_property('fog_inscattering_luminance', ue.LinearColor(.04, .055, .11, 1))
pp = spawn(ue.PostProcessVolume, ue.Vector(0, 0, 0)); pp.set_editor_property('unbound', True); s = pp.settings
for k, v in dict(bloom_intensity=.6, auto_exposure_method=ue.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=0.0, lumen_ray_lighting_mode=ue.LumenRayLightingModeOverride.HIT_LIGHTING_FOR_REFLECTIONS, vignette_intensity=.5).items(): s.set_editor_property('override_' + k, True); s.set_editor_property(k, v)
pp.set_editor_property('settings', s)
# te same kadry co w wersji przeglądarkowej: motor w (0, 22), kamera 3,7 m za nim
for n, p, t in (('kamera_jazda', (0, 18.0, 1.72), (0, 29, 1.5)), ('kamera_kosciol', (.6, 72, 1.72), (0, 95, 2.5))):
    c = spawn(ue.CineCameraActor, vec(p)); c.set_actor_label(n); c.set_actor_rotation(ue.MathLibrary.find_look_at_rotation(vec(p), vec(t)), False); c.camera_component.set_field_of_view(82); fs = c.camera_component.get_editor_property('focus_settings'); fs.set_editor_property('focus_method', ue.CameraFocusMethod.DISABLE); c.camera_component.set_editor_property('focus_settings', fs)   # bez rozmycia głębi, jak w web/
    if n == 'kamera_jazda': c.set_editor_property('auto_activate_for_player', ue.AutoReceiveInput.PLAYER0)   # Play od razu pokazuje kadr z jazdy
def lamp(cls, p, cd, rgb, radius, d=None):
    a = spawn(cls, vec(p)); c = a.light_component; c.set_mobility(ue.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units', ue.LightUnits.CANDELAS); c.set_editor_property('intensity', cd); c.set_light_color(ue.LinearColor(*rgb, 1)); c.set_editor_property('attenuation_radius', radius)
    if d: a.set_actor_rotation(ue.MathLibrary.make_rot_from_x(vec(d, False)), False); c.set_editor_property('inner_cone_angle', 10); c.set_editor_property('outer_cone_angle', 37)
lamp(ue.SpotLight, (0, 23.05, .97), 540, (1, .95, .86), 4000, (0, 1, -.1)); lamp(ue.PointLight, (0, 22.1, .25), .8, (.03, .75, 1), 400); lamp(ue.PointLight, (0, 20.8, .7), 1, (1, .015, .02), 400)
def shape(name, at, scale, mat):
    a = spawn(ue.StaticMeshActor, at); a.set_actor_label(name); c = a.static_mesh_component; c.set_static_mesh(EA.load_asset('/Engine/BasicShapes/Sphere')); c.set_material(0, mat); c.set_cast_shadow(False); a.set_actor_scale3d(ue.Vector(scale, scale, scale)); return a
shape('niebo', ue.Vector(0, 0, 0), 4000, SKY)
# deszcz: cienkie prostopadłościany w całej ulicy, spadają w materiale (WPO); gęstość jak w web/: 2600 na 15 x 9 x 24 m
ra = spawn(ue.Actor, ue.Vector(0, 0, 0)); ra.set_actor_label('deszcz'); sds = ue.get_engine_subsystem(ue.SubobjectDataSubsystem); root = sds.k2_gather_subobject_data_for_instance(ra)[0]
h, why = sds.add_new_subobject(ue.AddNewSubobjectParams(parent_handle=root, new_class=ue.InstancedStaticMeshComponent)); c = ra.get_component_by_class(ue.InstancedStaticMeshComponent)
if not c: raise RuntimeError(f'deszcz: {why}')
c.set_mobility(ue.ComponentMobility.MOVABLE); c.set_static_mesh(EA.load_asset('/Engine/BasicShapes/Cube')); c.set_material(0, RAIN); c.set_cast_shadow(False); c.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION); rnd = random.Random(7)
c.add_instances([ue.Transform(vec((rnd.uniform(-7.4, 7.4), rnd.uniform(-10, 135), rnd.uniform(9, 18))), ue.Rotator(0, 0, 0), ue.Vector(.006, .006, .42)) for _ in range(15700)], False)
LVL.save_current_level(); ue.log('Nocny Serock: gotowe')
