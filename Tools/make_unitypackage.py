#!/usr/bin/env python3
"""Build a .unitypackage (gzipped tar of guid/asset + asset.meta + pathname)
without Unity, using minimal generated .meta files (Unity applies default
import settings for anything not specified)."""
import io, os, tarfile, uuid, sys

ROOT = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner")
OUT = os.path.expanduser("~/workspace/PocketMiner.unitypackage")

INCLUDE_FILES = [
    "Models/PC/factory_v11_PC.fbx",
    "Models/PC/tablet_v2_PC.fbx",
    "Models/Quest/factory_Quest.fbx",
    "Models/Quest/tablet_v2_Quest.fbx",
]
# whole folders of small assets
for sub in ["Materials", "Icons", "Editor"]:
    d = os.path.join(ROOT, sub)
    for dirpath, _, files in os.walk(d):
        for f in files:
            if f.endswith((".png", ".cs")):
                INCLUDE_FILES.append(os.path.relpath(os.path.join(dirpath, f), ROOT))
INCLUDE_FILES = sorted(set(INCLUDE_FILES))

README = """POCKET MINER - セットアップ手順
================================
前提: VRChat SDK3 (VCC) + Modular Avatar を導入した Unity 2022.3 プロジェクト

1. このパッケージをインポート (Assets > Import Package > Custom Package)
2. Editor ツールでゲーム側アセットを生成:
   - PocketMinerGenerator / Purchase / Menu の各生成メニューを実行し、
     FXコントローラー・パラメータ・メニューを Assets/PocketMiner/Animators に生成
3. アバターのルートを選んで メニュー「PocketMiner/アバターに一括セットアップ」を実行
4. マテリアルは Unity 側で作成 (PC: 任意 / Quest: VRChat/Mobile 系シェーダー)
5. アップロード (Modular Avatar が自動マージ)

詳細は GitHub の GameDesign/AVATAR_SETUP.md を参照。
注意: 本パッケージは Unity を介さず生成したため、インポート設定は Unity の既定値です。
Animator の配線 (購入・テーマ切替・配置プリセット・位置調整・ショーケース) は
生成ツールと設計書に沿って Unity 側で仕上げる必要があります。
"""

def meta_for(path, guid):
    ext = os.path.splitext(path)[1].lower()
    head = f"fileFormatVersion: 2\nguid: {guid}\n"
    if ext == ".fbx":
        return head + """ModelImporter:
  serializedVersion: 22200
  internalIDToNameTable: []
  externalObjects: {}
  materials:
    materialImportMode: 2
    materialName: 0
    materialSearch: 1
    materialLocation: 1
  animations:
    legacyGenerateAnimations: 4
    bakeSimulation: 0
    resampleCurves: 1
    optimizeGameObjects: 0
    removeConstantScaleCurves: 0
    motionNodeName: 
    rigImportErrors: 
    rigImportWarnings: 
    animationImportErrors: 
    animationImportWarnings: 
    animationRetargetingWarnings: 
    animationDoRetargetingWarnings: 0
    importAnimatedCustomProperties: 0
    importConstraints: 1
    animationCompression: 1
    animationRotationError: 0.5
    animationPositionError: 0.5
    animationScaleError: 0.5
    wrapMode: 0
    exFBXUseFileUnits: 1
    bakeAxisConversion: 0
    preserveHierarchy: 0
    sortHierarchyByName: 1
  meshes:
    localBoneWeights: 
    meshCompression: 0
    addColliders: 0
    useSRGBMaterialColor: 1
    sortBonesByQuality: 0
    importVisibility: 1
    importBlendShapes: 1
    importCameras: 1
    importLights: 1
    nodeNameCollisionStrategy: 1
    fileIdsGeneration: 2
    swapUVChannels: 0
    generateSecondaryUV: 0
    useFileUnits: 1
    keepQuads: 0
    weldVertices: 1
    bakeMeshes: 0
    isReadable: 0
    useFileScale: 1
  tangentSpace:
    normalSmoothAngle: 60
    normalImportMode: 0
    tangentImportMode: 3
    normalCalculationMode: 4
  referencedClips: []
  importAnimation: 1
  humanDescription:
    serializedVersion: 3
    human: []
    skeleton: []
    armTwist: 0.5
    foreArmTwist: 0.5
    upperLegTwist: 0.5
    legTwist: 0.5
    armStretch: 0.05
    legStretch: 0.05
    feetSpacing: 0
    globalScale: 1
    rootMotionBoneName: 
    hasTranslationDoF: 0
    hasExtraRoot: 0
    skeletonHasParents: 1
  animationType: 0
  humanoidOversampling: 1
  avatarSetup: 0
  addHumanoidExtraRootOnlyWhenUsingAvatar: 1
  importBlendShapeDeformPercent: 1
  remapMaterialsIfMaterialImportModeIsNone: 0
  additionalBone: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""
    if ext == ".png":
        return head + """TextureImporter:
  internalIDToNameTable: []
  externalObjects: {}
  serializedVersion: 12
  mipmaps:
    mipMapMode: 0
    enableMipMap: 1
    sRGBTexture: 1
    linearTexture: 0
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
    alphaTestReferenceValue: 0.5
    mipMapFadeDistanceStart: 1
    mipMapFadeDistanceEnd: 3
  bumpmap:
    convertToNormalMap: 0
    externalNormalMap: 0
    heightScale: 0.25
    normalMapFilter: 0
    flipGreenChannel: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  vTOnly: 0
  ignoreMipmapLimit: 0
  grayScaleToAlpha: 0
  generateCubemap: 6
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 2048
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    aniso: 1
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  nPOTScale: 1
  lightmap: 0
  compressionQuality: 50
  spriteMode: 0
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: 0
  spritePivot: {x: 0.5, y: 0.5}
  spritePixelsToUnits: 100
  spriteBorder: {x: 0, y: 0, z: 0, w: 0}
  spriteGenerateFallbackPhysicsShape: 1
  alphaUsage: 1
  alphaIsTransparency: 0
  spriteTessellationDetail: -1
  textureType: 0
  textureShape: 1
  singleChannelComponent: 0
  flipbookRows: 1
  flipbookColumns: 1
  maxTextureSizeSet: 0
  compressionQualitySet: 0
  textureFormatSet: 0
  ignorePngGamma: 0
  applyGammaDecoding: 0
  swizzle: 50462976
  cookieLightType: 0
  platformSettings:
  - serializedVersion: 3
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    ignorePlatformSupport: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  spriteSheet:
    serializedVersion: 2
    sprites: []
    outline: []
    physicsShape: []
    bones: []
    spriteID: 
    internalID: 0
    vertices: []
    indices: 
    edges: []
    weights: []
    secondaryTextures: []
    nameFileIdTable: {}
  mipmapLimitGroupName: 
  pSDRemoveMatte: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""
    if ext == ".cs":
        return head + """MonoImporter:
  externalObjects: {}
  serializedVersion: 2
  defaultReferences: []
  executionOrder: 0
  icon: {instanceID: 0}
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""
    return head + """TextScriptImporter:
  externalObjects: {}
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""

def folder_meta(guid):
    return f"""fileFormatVersion: 2
guid: {guid}
folderAsset: yes
DefaultImporter:
  externalObjects: {{}}
  userData: 
  assetBundleName: 
  assetBundleVariant: 
"""

def add_entry(tf, guid, name, data: bytes):
    info = tarfile.TarInfo(f"{guid}/{name}")
    info.size = len(data)
    tf.addfile(info, io.BytesIO(data))

folders = set()
for rel in INCLUDE_FILES:
    parts = rel.split("/")[:-1]
    for i in range(len(parts)):
        folders.add("/".join(parts[: i + 1]))
folders = sorted(folders)

with tarfile.open(OUT, "w:gz") as tf:
    # project root folder chain: Assets, Assets/PocketMiner
    for folder in ["Assets", "Assets/PocketMiner"] + [f"Assets/PocketMiner/{f}" for f in folders]:
        guid = uuid.uuid4().hex
        add_entry(tf, guid, "asset.meta", folder_meta(guid).encode())
        add_entry(tf, guid, "pathname", folder.encode())
    # README as a text asset
    guid = uuid.uuid4().hex
    add_entry(tf, guid, "asset", README.encode())
    add_entry(tf, guid, "asset.meta", meta_for("README_SETUP.txt", guid).encode())
    add_entry(tf, guid, "pathname", b"Assets/PocketMiner/README_SETUP.txt")
    n = 0
    for rel in INCLUDE_FILES:
        full = os.path.join(ROOT, rel)
        guid = uuid.uuid4().hex
        with open(full, "rb") as fh:
            add_entry(tf, guid, "asset", fh.read())
        add_entry(tf, guid, "asset.meta", meta_for(rel, guid).encode())
        add_entry(tf, guid, "pathname", f"Assets/PocketMiner/{rel}".encode())
        n += 1
print(f"package written: {OUT} ({os.path.getsize(OUT)/1e6:.1f} MB, {n} assets + README)")
