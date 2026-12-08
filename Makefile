SHELL := /bin/sh
PAPERS := papers/sensitivity papers/quant archive/count-to-three archive/scan archive/tape archive/experts archive/architecture
TEXFLAGS := -interaction=nonstopmode -halt-on-error

.PHONY: all clean

all:
	@set -e; for dir in $(PAPERS); do \
	  for tex in $$dir/*.tex; do \
	    base=$$(basename $$tex); \
	    echo "==> $$dir/$$base (pass 1)"; \
	    ( cd $$dir && TEXINPUTS=".:figures:" pdflatex $(TEXFLAGS) $$base >/dev/null 2>&1 ) || { tail -40 $$dir/$${base%.tex}.log; exit 1; }; \
	    echo "==> $$dir/$$base (pass 2)"; \
	    ( cd $$dir && TEXINPUTS=".:figures:" pdflatex $(TEXFLAGS) $$base >/dev/null 2>&1 ) || { tail -40 $$dir/$${base%.tex}.log; exit 1; }; \
	  done; \
	done
	@echo "All papers built."

clean:
	rm -f papers/*/*.aux papers/*/*.log papers/*/*.out papers/*/*.synctex.gz
	rm -f archive/*/*.aux archive/*/*.log archive/*/*.out archive/*/*.synctex.gz
