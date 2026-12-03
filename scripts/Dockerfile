FROM node:22-bookworm-slim
# Verified local Pi release: 1.5.2. Override only with another exact version you verified.
ARG PI_PACKAGE=@earendil-works/pi-coding-agent@1.5.2
RUN npm install -g --ignore-scripts "$PI_PACKAGE" && pi --version
WORKDIR /task
