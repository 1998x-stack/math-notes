FROM node:22-bookworm-slim
ARG PI_PACKAGE=@mariozechner/pi-coding-agent
RUN npm install -g "$PI_PACKAGE" && pi --version
WORKDIR /task
