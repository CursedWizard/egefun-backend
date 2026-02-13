#!/bin/bash
# rsync -rvu --exclude 'frontend' ./ root@frostgem.ru:/server 
rsync -rvu --exclude 'html_storage' --exclude 'backend/media' --exclude 'frontend' --exclude 'data' ./ root@frostgem.ru:/server 
