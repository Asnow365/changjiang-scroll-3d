# 原画、地理资料与创作说明

## 一卷画

本次按台北故宫博物院所藏《宋夏圭長江萬里圖　卷》取景，作品号故畫00096700000，绢本，画心 26.8 × 1,115.3 厘米。馆方根据笔法提出明代浙派的可能，故题作旧传夏圭。馆藏资料署名为「宋夏圭長江萬里圖　卷。國立故宮博物院，台北，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) @ [www.npm.gov.tw](https://www.npm.gov.tw/)」。[九处原画细读与来源](reference/README.md)另附参考图的公有领域说明。

建模从峭壁下的一叶船、三名牵纤者、一队驮畜、分头撑船的舟子、洲渚与远帆等画面取意。长卷的山水次序和实地走向有差异，模型选取实地地形，用制作的建筑、船舶、人物和树木重排画中的景物。岳阳楼、黄鹤楼式建筑和夜间行舟是此次创作的延伸。不可据此判断原画的创作年代、具体地名或古代岸线。

## 一条江

- 高程使用 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) 的 GeoTIFF 图层。第 9 级，横向 402–431，纵向 205–215，共 330 张。Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. Global ETOPO1 terrain data courtesy of the U.S. National Oceanic and Atmospheric Administration. 具体来源与许可见 [Tilezen 数据说明](https://github.com/tilezen/joerd/blob/master/docs/data-sources.md)及[署名表](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)。
- 干流连接关系采用 [HydroRIVERS v1.0，亚洲](https://www.hydrosheds.org/products/hydrorivers)，HydroSHEDS，© WWF。Lehner, B. & Grill, G. (2013). [Global river hydrography and network routing](https://doi.org/10.1002/hyp.9740). *Hydrological Processes* 27, 2171–2186. 从宜宾处的 HYRIV_ID 40742573 出发，依 NEXT_DOWN 追踪 729 段。沿江阴以东的分汊以若干引导点选定崇明岛南侧水道。仓库提供派生的艺术模型与处理程序，原始河网由构建脚本从提供方下载，使用时请遵守 [HydroSHEDS 许可](https://www.hydrosheds.org/page/license)。
- 常年水面参考 [JRC Global Surface Water v1.4](https://global-surface-water.appspot.com/download)，Occurrence，1984–2021，六幅栅格。Source: EC JRC/Google. Pekel, J.-F., Cottam, A., Gorelick, N. & Belward, A. S. (2016). [High-resolution mapping of global surface water and its long-term changes](https://doi.org/10.1038/nature20584). *Nature* 540, 418–422. 经重投影、平均采样后选取出现频率 ≥ 52% 的像元，按地貌取舍。海岸补充使用 [Natural Earth 1:10m Land](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/) 公有领域数据。
- 平面投影为 WGS84 等距圆柱，中央经线 113.33°E、原点纬度 30.2°N、标准纬线 30°N。水平一格 250 米，输出地面约 1,952 × 640 千米。岸边与山地保留更多顶点，外围逐级简化。Y 轴向上，X 轴向东，负 Z 向北。全江水面归零，山形用相对高差重塑。选线依照河网附近的高频水面，在低分辨率栅格间补齐连续河槽，并为船队留出空间。2,671 千米是模型中心线的投影长度。
- [输入校验表](src/inputs.sha256)列出 338 个原始文件。水位地貌跨越多个年份，水库与围垦等现代变化仍会反映在画面上。微缩比例、河宽、海拔和相机路径都经过艺术调整，仅供欣赏。

## 声与画

《江行万里》配乐为程序创作，采用五声音阶，在 18 小节内交织弹拨、箫声、弓弦、鼓、金属泛音和水声，全部用 [Python 合成](src/music.py)，无外部录音。渲染器、游览器和基础造型沿用本系列的制作工具。本卷新增牵纤、驮畜、楼塔、大型桨船、松枝及岸市等几何造型，电影、动图和长图都从同一组几何数据取景。
