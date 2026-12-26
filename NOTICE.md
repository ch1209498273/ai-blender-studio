# 开放范围和鸣谢 / Licensing and attribution

AI Blender Studio v0.2.1 combines open source tools with a separately licensed film showcase. A license on one part does not cover the others.

|内容 / Scope|许可 / Terms|
|---|---|
|`.agents/skills/` 下的技能与脚本、启动器、网页代码、标志、测试与打包检查工具 / Skills, scripts, launchers, site code, mark and tests|[GPL-3.0-or-later](LICENSE)，保留许可与源代码。有关 Blender Python 脚本的说明见 [Blender License](https://www.blender.org/about/license/)。|
|仓库根目录的原创指南、案例文字和站点原创解说 / Original guides and editorial copy|[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，署名 AI Blender Studio，附许可链接并说明改动。引用资料由各自权利人保留原权利。|
|独立示例生成的铜球与雨巷场景数据及 `docs/media/` 下的 `copies.webp`、`shared.webp`、`lantern-day.webp`、`lantern-dusk.webp`、`lantern-looks.webp`（日景与黄昏选择图）、`lantern-turn.mp4`（两个三秒实渲转角并排编码，无声） / Independent sphere and alley data, stills and a silent comparison clip|[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。生成器代码仍按 GPL 分发。|
|`docs/media/wuchang-1871.mp4` 及其低带宽副本 `wuchang-360.webm`、street、gate、tower、steps、hall、north、river、study 八张 WebP 与 `chapters.webp` 章节缩略图 / Case film, eight case renders and the chapter thumbnail sheet|仅作作品展示，保留权利。代码和文档许可不授予这些作品的独立转载、二次制作或商业使用权。Film and case renders are excluded from the open licenses. All rights reserved, subject to applicable law and platform terms.|
|`docs/media/thomson.webp` / Historic photograph|John Thomson, *The Wu-Chang Tower*, Beinecke Rare Book & Manuscript Library, Yale University. [Wikimedia Commons 文件页及许可说明](https://commons.wikimedia.org/wiki/File:THE_WU-CHANG_TOWER.jpg)标注公有领域。展示副本缩放并转码为 WebP。图录出处见 [第三卷](https://en.wikisource.org/wiki/Illustrations_of_China_and_Its_People/Volume_3#THE_WU-CHANG_TOWER.)。|
|《深海邮局》《睡莲灯》的网页影片、两张海报和十二张对照图 / Tidepost and Lily Light, both films, both posters and twelve comparison stills|仅作作品展示，保留权利。包括 `docs/media/` 下以 `tidepost` 或 `lily` 开头的 MP4 和 WebP 文件。All rights reserved, subject to applicable law and platform terms. Excluded from the code, documentation and demo licenses.|

公开仓库中的文件可以被浏览和复刻，详见 [GitHub 服务条款 D 节](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#d-user-generated-content)。复制代码和技能时可以只取工具目录、依赖声明与许可。需要展示影视作品时请另行取得相应授权。三部作品的完整 Blender 工程、专用创作脚本、原始素材及独立音轨均未公开。

## 两部原创短片 / Original shorts

两部短片均由 AI 按试用创意编写独立场景脚本，经 Blender 实渲、审看和修改后输出。网页对照图取自对应版本的同帧渲染，文件名中的 `a` 是修改前，`b` 是修改后。相机调整和检查机位另作标注。两部作品均未使用外部模型、图像或录音。

每片提供 H.264 和 AV1 两份 MP4。网站在支持 AV1 的浏览器中优先加载体积更小的 `-av1.mp4`。两个版本都来自同一组 640 × 360、24 fps 渲染帧，音轨保持一致。「单独播放」链接指向 H.264 版。Both encodings use the same rendered frames and soundtrack. The direct MP4 links use H.264.

- [深海邮局 · Tidepost](https://ch1209498273.github.io/ai-blender-studio/tidepost.html) · 7 秒，168 帧。海报为第 37 帧的单独高清渲染。水声、气泡及机械拟音单独合成后混入影片。Original synthesized foley was added in post.
- [睡莲灯 · Lily Light](https://ch1209498273.github.io/ai-blender-studio/lily.html) · 3 秒，72 帧，海报取自主镜头第 64 帧。无声。Silent film.

## 《1871：黄鹤楼下》来源记录 / Tower film credits

影片为历史题材三维创作。场景使用的第三方原始模型、纹理、现代拟音与环境录音均未随代码单独分发。以下按制作记录列出采用的 CC0 核心资产、材质及声音。独立来源页面的许可各自适用。展示影片无旁白。

### 人物与材质 / Character base and materials

- [MakeHuman Community / MPFB2, MakeHuman core data. See authors in base.obj.](https://github.com/makehumancommunity/mpfb2/tree/master/src/mpfb/data)
- [rough_wood · Poly Haven · Rob Tuytel](https://polyhaven.com/a/rough_wood)
- [fine_grained_wood · Poly Haven · Rob Tuytel](https://polyhaven.com/a/fine_grained_wood)
- [white_plaster_rough_01 · Poly Haven · Rob Tuytel](https://polyhaven.com/a/white_plaster_rough_01)
- [rough_linen · Poly Haven · colormass, Rico Cilliers](https://polyhaven.com/a/rough_linen)
- [dirt_floor · Poly Haven · eye-candy.xyz](https://polyhaven.com/a/dirt_floor)
- [bamboo_veneer · Poly Haven · Jenelle van Heerden](https://polyhaven.com/a/bamboo_veneer)
- [worn_rock_natural_01 · Poly Haven · Rob Tuytel, Dimitrios Savva](https://polyhaven.com/a/worn_rock_natural_01)

### 环境与拟音 / Ambience and foley

- [FOLEY_Footsteps_Sidewalk_002.wav by conleec](https://freesound.org/people/conleec/sounds/149232/)
- [paving_11a_sneakers_walk.wav by sturmankin](https://freesound.org/people/sturmankin/sounds/273077/)
- [Wooden Planks 01.wav by Tim_Verberne](https://freesound.org/people/Tim_Verberne/sounds/537755/)
- [Sliding wooden shutter with a clunk.wav by ross_sinc](https://freesound.org/people/ross_sinc/sounds/444793/)
- [Wood Plank Pushed On Wood Floor Long by papimre](https://freesound.org/people/papimre/sounds/710621/)
- [Foley_Object_Wood_Basket_Creaks_Stereo.wav by Nox_Sound](https://freesound.org/people/Nox_Sound/sounds/585735/)
- [Foley - Cotton clothes rustling - Fabric movement sound.wav by khenshom](https://freesound.org/people/khenshom/sounds/481075/)
- [Kneading Bread.wav by PrincessGrace](https://freesound.org/people/PrincessGrace/sounds/323769/)
- [Kneading dough in metal pot by jb_stems](https://freesound.org/people/jb_stems/sounds/612769/)
- [Ceramic Tink by OwlStorm](https://freesound.org/people/OwlStorm/sounds/209014/)
- [Ceramic Plate Sounds.wav by bbrocer](https://freesound.org/people/bbrocer/sounds/382648/)
- [Chinese speaking crowd by Lenguaverde](https://freesound.org/people/Lenguaverde/sounds/401906/)
- [market walk good detail calm quiet less bg traffic voices steps activity Beijing, China.flac by kyles](https://freesound.org/people/kyles/sounds/452405/)
- [Sparrows in shrubs around 10am in the morning.mp3 by bunting](https://freesound.org/people/bunting/sounds/451301/)
- [Water_Lapping_River.wav by ceich93](https://freesound.org/people/ceich93/sounds/318064/)

## 运行工具 / Runtime

Python、Blender、Pillow、psutil 和 FFmpeg 由使用者在本地提供，依各自许可分发。本项目为独立工作流，与 Blender Foundation、OpenAI、GitHub 和史料收藏机构没有隶属或背书关系。
