.PHONY: all test fit cad proto drawings power board viewer schematic kicad clean

all: schematic board test fit drawings power cad proto viewer

proto:
	uv run python tools/prototype_kit.py

board:
	uv run python -m electrical.gen.board

viewer: cad drawings board
	uv run python tools/viewer.py

test:
	uv run pytest -q

fit:
	uv run python -m mechanical.lens_mech.checks

drawings:
	uv run python -m mechanical.lens_mech.drawings

cad:
	uv run python -m mechanical.lens_mech.cad

power:
	uv run python tools/power_budget.py > /dev/null
	uv run python tools/space_budget.py

schematic:
	uv run python -m electrical.gen
	uv run python -m electrical.gen.checks

kicad: schematic
	tools/kicad.sh schematic
	uv run python -m electrical.gen.checks

clean:
	rm -f mechanical/out/*.step mechanical/out/*.stl mechanical/out/*.svg mechanical/out/fit-report.json
