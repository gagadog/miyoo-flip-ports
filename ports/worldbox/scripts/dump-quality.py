#!/usr/bin/env python3
import UnityPy

p = "/mnt/d/wendang/默认项目/worldbox-port/game/assets/bin/Data/globalgamemanagers"
env = UnityPy.load(p)
for obj in env.objects:
    if obj.type.name != "QualitySettings":
        continue
    tree = obj.read_typetree()
    levels = tree.get("m_QualitySettings", [])
    print("current", tree.get("m_CurrentQuality"), "levels", len(levels))
    for i, l in enumerate(levels):
        keep = ("m_Name", "m_AntiAliasing", "m_Shadows", "m_PixelLightCount",
                "m_TextureQuality", "m_AnisotropicTextures", "m_VSyncCount",
                "m_RealtimeReflectionProbes", "m_BillboardsFaceCameraPosition",
                "m_LodBias", "m_MaximumLODLevel", "m_SkinWeights")
        print(f"--- level {i} ---")
        for k in keep:
            if k in l:
                print("   ", k, l[k])
            else:
                print("   ", k, "(missing)")
    break
