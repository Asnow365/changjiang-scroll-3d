# 长江万里图 · 江行万里

**中国长卷三维重绘　卷六**　｜　旧传夏圭　｜　宜宾至东海

[**观看 36 秒影片**](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/Changjiang.mp4)　·　[**下载全景 GLB**](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/Changjiang.glb)　·　[**下载离线游览**](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/Changjiang.html)　·　[**展开水墨长卷**](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/Changjiang-Scroll.jpg)　·　[**完整工程 ZIP**](https://github.com/Asnow365/changjiang-scroll-3d/archive/refs/heads/main.zip)

[![从绝壁之间望向峡口，水面上的亮光掠过船篷。](media/Gorge.webp)](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/Changjiang.mp4)

**峡江行舟**　两岸的石壁几乎合拢。沿着水面上一根细线往岸上看，能找到[弓身拉纤的三个人](media/Trackers.jpg)。

[![浔阳舟市。大帆从近处掠过，后面露出驮队、酒旗和临水屋舍。](media/Port.webp)](media/Port.jpg)

**浔阳舟市**　风把帆吹得微微鼓起。靠岸处有挑担的行人、上货的木栈，往[岸上](media/Banks.jpg)走几步，树下歇着一队驮畜。

[![京口暮色，檐角与斜帆在水面上相映。](media/Evening.webp)](media/Evening.jpg)

**京口晚渡**　塔身接住最后一点日光，江水由淡墨转成浅绛。

[![月色照亮江面，舟市沿岸的灯火映在水里。](media/Lights.webp)](media/Lights.jpg)

**月下归帆**　天黑后回望舟市。近岸还亮着灯，船已经往[海口](media/Moon.jpg)去了。

## 从右向左展卷

[![水墨通景。右端川江群峰，江面时宽时窄，左端在崇明岛以南入海。](media/Scroll.jpg)](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/Changjiang-Scroll.jpg)

[**全卷 51,520 × 1,400**](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/Changjiang-Scroll.jpg)　下载后从最右端看起。正交相机沿江移动取景，保留河湾的起伏。想对照实际方位，请在游览页点「全境」，图上北下南，宜宾在左。

[**舟市近卷 13,440 × 2,464**](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/media/Wharf.jpg)　放大到原尺寸，沿码头看帆骨、篷顶、桅绳和船上的人。

[![岸上有酒旗和驮畜，江中有载货的帆船。](media/First.jpg)](https://raw.githubusercontent.com/Asnow365/changjiang-scroll-3d/main/media/Wharf.jpg)

## 原卷与实地

取景参考台北故宫博物院藏《宋夏圭長江萬里圖　卷》。作品旧传夏圭，馆方据笔法提出明代浙派画家仿作的可能。[原画与九处细读](reference/README.md)标出了纤绳、驮驴、横松、夹岸行舟和远滩的位置。

三维场景向上游延伸至宜宾，沿重庆、三峡、宜昌、荆州，过洞庭湖口、武汉、九江、安庆、南京、镇江，再从崇明岛南侧入海。采用现代高程、河网和卫星观测水体，选取的中心线约 **2,671 千米**。长江源头至宜宾的金沙江段未纳入本卷。

为了在群山之间看清小船，以一张连续地形网格承载水陆，抬高山势，适度拓宽河槽。微缩树屋、楼塔和人物相对地貌放大，聚落集中在几个渡口，沿江仍有大片空山。借用了[岳阳楼](media/Dongting.jpg)和[黄鹤楼](media/Crane.jpg)的轮廓，楼址、舟行、人物和月景均为创作安排。详见[数据来源与取舍](CREDITS.md)。

## 进入画中

**离线游览**　将 `Changjiang.html` 保存到本机，用支持 WebGL 2 的新版浏览器打开。模型已嵌入，无需启动服务器。点击「沿江游览」可看五分钟连续航程。点「全境」可直接选地名，窄屏会缩减标注。

| 操作 | 用法 |
| --- | --- |
| 空格、进度条 | 播放、暂停或定位。约 1 分 16 秒抵达峡江，3 分 10 秒靠近舟市 |
| 拖动、滚轮或双指 | 环绕与缩放。按住 Shift 拖动可平移 |
| 数字 1–6 | 舟市、峡口、纤夫、洞庭、京口、全境 |
| N、H | 切换月夜、隐藏界面。双击画面也可隐藏或恢复界面 |

**三维模型**　`Changjiang.glb` 含一个场景、一个总根节点、连续地形与可单独编辑的物件。展开实例约 439 万个三角面，含 133 座建筑、12 座码头、94 艘船、330 名人物和 1,608 株树木。93 艘船随水起伏，牵纤船固定以保持绳索相接。133 名岸上人物有轻微摆动，其余人物保留造型姿态。

Blender 导入 glTF 2.0 后，设为 24 帧每秒、画幅 16∶7，播放第 0 至 7,200 帧。选择「沿江行舟」相机并切到相机视图。材质预览可见顶点色，电影里的绢纹、墨线、水面倒影、云雾和昼夜变化由渲染器绘制。

**展示影片**　`Changjiang.mp4` 从同一座场景选取 12 个镜头，36 秒，1,792 × 784，24 fps，H.264 与 48 kHz AAC 立体声。无对白，原创合成配乐。四张动图各 80 帧、循环五秒。

## 校验和重建

解压完整工程后在项目根目录执行 `make verify` 检查发布文件。仅观看和导入模型时无需重建。

重建环境为 Linux、Python 3.12、GDAL 命令行工具、curl、GNU Make、支持 C++17 的 g++ 及带 libx264 的 FFmpeg。建议预留 8 GB 内存及 5 GB 磁盘。首轮构建将从各数据提供方下载地形、水系与海岸资料。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
make all
make media-check
make blender
```

最后一行需要 Blender。水系追踪见 [river.py](src/river.py)，地形细分见 [ground.py](src/ground.py)，物件摆放见 [scene.py](src/scene.py)，绘制与取景分别见 [ink.cpp](src/ink.cpp) 和 [showcase.py](src/showcase.py)。不同计算机重算的光影和编码可能有细微差别。

[上一卷 · 富春山居图](https://github.com/Asnow365/fuchun-scroll-3d)
