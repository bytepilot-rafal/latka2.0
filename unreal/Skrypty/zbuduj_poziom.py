"""Składa Nocny Serock w edytorze Unreala. NIEPRZETESTOWANE: powstało bez dostępu do Unreala, więc nazwy w API mogą wymagać poprawek.
Edytor: Tools > Execute Python Script. Źródła w ../Zrodla są w metrach, układ Blendera: X w bok, Y wzdłuż ulicy, Z w górę."""
import json, os, unreal as ue
SRC = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Zrodla'); DST = '/Game/Serock'
AT, EA, ME = ue.AssetToolsHelpers.get_asset_tools(), ue.EditorAssetLibrary, ue.MaterialEditingLibrary
ACT, LVL = ue.get_editor_subsystem(ue.EditorActorSubsystem), ue.get_editor_subsystem(ue.LevelEditorSubsystem)

def load(name):
    t = ue.AssetImportTask(); t.filename = os.path.join(SRC, name); t.destination_path = DST + '/' + name.split('.')[0]; t.automated = t.replace_existing = t.save = True
    AT.import_asset_tasks([t]); return [EA.load_asset(p) for p in EA.list_assets(t.destination_path, recursive=True)]
def tex(name, kind):
    t = next(a for a in load(name + '.png') if isinstance(a, ue.Texture2D)); t.set_editor_property('srgb', kind == 'c')
    if kind != 'c': t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_NORMALMAP if kind == 'n' else ue.TextureCompressionSettings.TC_MASKS)
    EA.save_loaded_asset(t); return t

def material(name):
    p = f'{DST}/Materialy/M_{name}'
    if EA.does_asset_exist(p): EA.delete_asset(p)
    return AT.create_asset('M_' + name, DST + '/Materialy', ue.Material, ue.MaterialFactoryNew())
def node(m, cls, x, y, **kw):
    e = ME.create_material_expression(m, cls, x, y)
    for k, v in kw.items(): e.set_editor_property(k, v)
    return e
P = ue.MaterialProperty
def mul(m, a, ao, b, bo, x, y):
    e = node(m, ue.MaterialExpressionMultiply, x, y); ME.connect_material_expressions(a, ao, e, 'A'); ME.connect_material_expressions(b, bo, e, 'B'); return e
def surface(name, wet):          # tekstura x kolor wierzchołków, mokra powierzchnia = mniejsza szorstkość
    m = material(name); st = ue.MaterialSamplerType
    c = node(m, ue.MaterialExpressionTextureSample, -900, 0, texture=tex(name + '_c', 'c')); v = node(m, ue.MaterialExpressionVertexColor, -900, 260)
    ME.connect_material_property(mul(m, c, 'RGB', v, '', -500, 0), '', P.MP_BASE_COLOR)
    r = node(m, ue.MaterialExpressionTextureSample, -900, 500, texture=tex(name + '_r', 'r'), sampler_type=st.SAMPLERTYPE_MASKS); k = node(m, ue.MaterialExpressionConstant, -900, 760, r=wet)
    ME.connect_material_property(mul(m, r, 'R', k, '', -500, 500), '', P.MP_ROUGHNESS)
    n = node(m, ue.MaterialExpressionTextureSample, -900, 900, texture=tex(name + '_n', 'n'), sampler_type=st.SAMPLERTYPE_NORMAL); ME.connect_material_property(n, 'RGB', P.MP_NORMAL)
    ME.recompile_material(m); return m
def emissive(name, strength, texture=None):
    m = material(name); m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
    s = node(m, ue.MaterialExpressionTextureSample, -900, 0, texture=texture) if texture else node(m, ue.MaterialExpressionVertexColor, -900, 0)
    ME.connect_material_property(mul(m, s, 'RGB' if texture else '', node(m, ue.MaterialExpressionConstant, -900, 300, r=strength), '', -500, 0), '', P.MP_EMISSIVE_COLOR); ME.recompile_material(m); return m
def plain(name, rough, metal):
    m = material(name); ME.connect_material_property(node(m, ue.MaterialExpressionVertexColor, -600, 0), '', P.MP_BASE_COLOR)
    ME.connect_material_property(node(m, ue.MaterialExpressionConstant, -600, 250, r=rough), '', P.MP_ROUGHNESS); ME.connect_material_property(node(m, ue.MaterialExpressionConstant, -600, 400, r=metal), '', P.MP_METALLIC); ME.recompile_material(m); return m

MAT = {k: surface(k, w) for k, w in dict(asphalt=.25, paving=.45, plaster=.8, brick=.8, metal=.8).items()}
MAT.update(sign=emissive('sign', 12, tex('signs', 'c')), glow=emissive('glow', 18), glass=emissive('glass', 1.2), tower=plain('tower', .7, 0))   # glass: do zamiany na wnętrza (rooms.png)
MAT.update({'r_' + k: plain('r_' + k, *v) for k, v in dict(paint=(.15, 0), chrome=(.18, 1), rubber=(.65, 0), leather=(.4, 0), fur=(.85, 0), cloth=(.9, 0)).items()}, r_glow=emissive('r_glow', 25))

# Ponowne uruchomienie: new_level nie nadpisuje istniejącego poziomu, więc otwieramy go i usuwamy tylko aktorów z tagiem skryptu.
# Rzeczy dodane ręcznie (kałuże, deszcz) zostają.
MAP, TAG = DST + '/Nocny_Serock', 'zbuduj_poziom'
def opened(): return ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0] == MAP
def tagged(): return [a for a in ACT.get_all_level_actors() if TAG in [str(t) for t in a.tags]]
if EA.does_asset_exist(MAP):
    if not opened() and not LVL.load_level(MAP): raise RuntimeError(f'nie udało się otworzyć {MAP}')
    for a in tagged(): ACT.destroy_actor(a)
    if tagged(): raise RuntimeError('nie udało się usunąć aktorów z poprzedniego uruchomienia')
elif not LVL.new_level(MAP): raise RuntimeError(f'nie udało się utworzyć {MAP}')
if not opened(): raise RuntimeError(f'otwarty jest inny poziom niż {MAP}, przerywam')
def own(a): a.tags = [TAG]; return a
def spawn(cls, at): return own(ACT.spawn_actor_from_class(cls, at))
def mesh(name): return next(a for a in load(name + '.glb') if isinstance(a, ue.StaticMesh))
# znacznik leży w Blenderze w (10, 20, 30) m: z jego położenia odczytujemy układ osi i skalę po imporcie
b = mesh('znacznik').get_bounds().origin; q = [b.x, b.y, b.z]; AX = []
for want in (10, 20, 30): i = min(range(3), key=lambda k: abs(abs(q[k]) / max(map(abs, q)) * 30 - want)); AX.append((i, q[i] / want))
def vec(p, scale=True):
    o = [0, 0, 0]
    for k, (i, s) in enumerate(AX): o[i] = p[k] * (s if scale else (1 if s > 0 else -1))
    return ue.Vector(*o)
def put(name, at=(0, 0, 0)):
    a = own(ACT.spawn_actor_from_object(mesh(name), vec(at))); a.set_actor_label(name); c = a.static_mesh_component
    for s in c.get_material_slot_names():
        k = next((k for k in sorted(MAT, key=len, reverse=True) if k in str(s)), None)
        if k: c.set_material_by_name(s, MAT[k])
        else: ue.log_warning(f'brak materiału dla {s}')
    return a
def width_axis(l):               # kierunek boku sx, tak samo jak w tools/scene.py: oś neonu albo poziomo w poprzek światła
    if l['axis']: return l['axis']
    x, y, z = l['d']; return (y, -x, 0) if abs(z) < .95 * (x * x + y * y + z * z) ** .5 else (-z, 0, x)
put('ulica'); put('latka', (0, 22, 0))
for l in json.load(open(os.path.join(SRC, 'swiatla.json'))):
    cls = ue.RectLight if l['d'] else ue.PointLight; a = spawn(cls, vec(l['p'])); c = a.light_component; c.set_mobility(ue.ComponentMobility.MOVABLE)
    if l['d']:
        a.set_actor_rotation(ue.MathLibrary.make_rot_from_xy(vec(l['d'], False), vec(width_axis(l), False)), False)   # X = kierunek świecenia, Y = source_width
        c.set_editor_property('source_width', l['sx'] * 100); c.set_editor_property('source_height', l['sy'] * 100)
    c.set_light_color(ue.LinearColor(*l['rgb'], 1)); c.set_editor_property('intensity_units', ue.LightUnits.LUMENS); c.set_editor_property('intensity', l['w'] * 60); c.set_editor_property('attenuation_radius', 1800); c.set_cast_shadows(l['w'] > 60)
sky = spawn(ue.SkyLight, ue.Vector(0, 0, 500)); sky.light_component.set_mobility(ue.ComponentMobility.MOVABLE); sky.light_component.set_editor_property('intensity', .15)
f = spawn(ue.ExponentialHeightFog, ue.Vector(0, 0, 0)).component; f.set_editor_property('fog_density', .02); f.set_editor_property('enable_volumetric_fog', True)
pp = spawn(ue.PostProcessVolume, ue.Vector(0, 0, 0)); pp.set_editor_property('unbound', True); s = pp.settings
for k, v in dict(bloom_intensity=.9, auto_exposure_method=ue.AutoExposureMethod.AEM_MANUAL, auto_exposure_bias=10.0, vignette_intensity=.5).items(): s.set_editor_property('override_' + k, True); s.set_editor_property(k, v)
pp.set_editor_property('settings', s)
# te same kadry co w wersji przeglądarkowej: motor w (0, 22), kamera 3,7 m za nim
for n, p, t in (('kamera_jazda', (0, 18.0, 1.72), (0, 29, 1.5)), ('kamera_kosciol', (.6, 72, 1.72), (0, 95, 2.5))):
    c = spawn(ue.CineCameraActor, vec(p)); c.set_actor_label(n); c.set_actor_rotation(ue.MathLibrary.find_look_at_rotation(vec(p), vec(t)), False); c.camera_component.set_field_of_view(82)
LVL.save_current_level(); ue.log('Nocny Serock: gotowe')
