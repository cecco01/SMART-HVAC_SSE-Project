#!/bin/bash
mkdir -p ./tmp
pyreverse --verbose -s 1 -o dot -p development -d ./tmp .
unflatten -l 4 -c 3 ./tmp/classes_development.dot > ./tmp/classes_development_compact.dot
unflatten -l 4 -c 3 ./tmp/packages_development.dot > ./tmp/packages_development_compact.dot
dot -Tsvg ./tmp/classes_development_compact.dot -o ./tmp/class_diagram.svg
dot -Tsvg ./tmp/packages_development_compact.dot -o ./tmp/packages_diagram.svg
convert ./tmp/class_diagram.svg ./tmp/class_diagram.png
convert ./tmp/packages_diagram.svg ./tmp/packages_diagram.png

