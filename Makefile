.NOTPARALLEL:
export PYTHONPATH := $(CURDIR)/src
export PYTHONDONTWRITEBYTECODE := 1
export OPENBLAS_NUM_THREADS := 1
export CITY_LIB := $(CURDIR)/paint.so
export SHADE_LIB := $(CURDIR)/paint.so
.PHONY: media-check all scene model gallery tour loop film scroll check blender verify
all: model gallery scroll loop tour film check

data/projected: src/prepare.sh src/inputs.sha256
	bash src/prepare.sh
	touch $@

demo/cache/route.npy: data/projected src/river.py
	python3 src/river.py

demo/cache/t.bin: demo/cache/route.npy src/ground.py
	python3 src/ground.py

demo/cache/land.bin: demo/cache/t.bin src/scene.py src/bridges.py src/craft.py src/grove.py src/watercity.py src/fleet.py src/towers.py src/haulers.py
	python3 src/scene.py

scene: demo/cache/land.bin

paint.so: src/ink.cpp
	$(CXX) -std=c++17 -Ofast -march=native -shared -fPIC $< -o $@

Changjiang.glb: demo/cache/land.bin src/model.py
	python3 src/model.py

model: Changjiang.glb

media/First.jpg: demo/cache/land.bin paint.so src/showcase.py src/views.py
	python3 src/showcase.py gallery

gallery: media/First.jpg

demo/shade.npy: demo/cache/land.bin paint.so src/pack.py
	python3 -c "from pack import shade; shade()"

Changjiang.html: Changjiang.glb media/First.jpg demo/shade.npy src/pack.py src/tour.html
	python3 src/pack.py

tour: Changjiang.html

loop: paint.so demo/cache/land.bin
	python3 src/loops.py

scroll: paint.so demo/cache/land.bin
	mkdir -p media
	python3 src/scroll.py
	python3 src/shore.py

demo/river.wav: src/music.py
	mkdir -p demo
	python3 src/music.py

Changjiang.mp4: demo/river.wav paint.so demo/cache/land.bin src/showcase.py src/views.py
	python3 src/showcase.py movie

film: Changjiang.mp4

check: model
	python3 src/audit.py

blender: model
	blender -b --factory-startup --python-exit-code 1 -P src/validate_blender.py

verify:
	sha256sum --check --quiet SHA256SUMS

media-check:
	python3 src/media_check.py
