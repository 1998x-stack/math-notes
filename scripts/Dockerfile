FROM node:22-bookworm-slim
# Override with the exact Pi package/version you have verified locally.
ARG PI_PACKAGE=@earendil-works/pi-coding-agent
RUN npm install -g --ignore-scripts "$PI_PACKAGE" && pi --version
WORKDIR /task
