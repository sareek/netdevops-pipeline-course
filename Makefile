# Short names for the commands you run every day.
# Type "make up", "make test" or "make down" instead of the long commands.

TOPO := lab/topology.clab.yml

.PHONY: help render check up test down restart

help:            ## Show this list
	@grep -E '^[a-z-]+:.*##' Makefile | sed 's/:.*##/ -/'

render:          ## Write router configs from network.yml
	python3 scripts/render.py

check:           ## Fast checks of the plan, no routers needed (about 1 second)
	python3 scripts/render.py --check
	python3 -m pytest -v -m "not lab" tests

up: render       ## Write the configs, then start the practice routers
	sudo containerlab deploy -t $(TOPO) --reconfigure

test:            ## Run every test (plan checks + tests on the running routers)
	python3 -m pytest -v tests

down:            ## Stop and delete the practice routers
	sudo containerlab destroy -t $(TOPO) --cleanup

restart: down up ## Start again from a clean lab
