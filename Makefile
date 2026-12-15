# Short names for the commands you run every day.
# Type "make up", "make test" or "make down" instead of the long commands.

TOPO := lab/topology.clab.yml

.PHONY: help up test down restart

help:            ## Show this list
	@grep -E '^[a-z-]+:.*##' Makefile | sed 's/:.*##/ -/'

up:              ## Start the practice routers
	sudo containerlab deploy -t $(TOPO) --reconfigure

test:            ## Run every test against the running routers
	python3 -m pytest -v tests

down:            ## Stop and delete the practice routers
	sudo containerlab destroy -t $(TOPO) --cleanup

restart: down up ## Start again from a clean lab
