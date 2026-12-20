.PHONY: all pdf web html test
all pdf web:
	python make.py $@
html: web
test:
	python -m unittest discover -s tests
