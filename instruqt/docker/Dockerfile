# ABOUTME: Sandbox image for the Durable AI Agents Webinar.
# Bakes in: Python 3.10 + uv, Temporal CLI, the three webinar modules and
# their Python deps (including the bundled F1 MCP server), mitmproxy,
# the network control panel, and code-server.
#
# Build context must be the ai-agents-webinar repository root.
#
# The lab-start setup-workshop script stages /opt/workshop -> /root/workshop,
# starts background services, and injects the OPENAI_API_KEY secret.

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV WORKSPACE=/opt/workshop
ENV PYTHONUNBUFFERED=1

# ── 1. System packages ────────────────────────────────────────────────────────
# Use GCP regional mirror for reliability inside GCP-hosted Instruqt sandboxes.
RUN echo "deb http://us-central1.gce.archive.ubuntu.com/ubuntu jammy main restricted universe multiverse" > /etc/apt/sources.list \
    && echo "deb http://us-central1.gce.archive.ubuntu.com/ubuntu jammy-updates main restricted universe multiverse" >> /etc/apt/sources.list \
    && echo "deb http://us-central1.gce.archive.ubuntu.com/ubuntu jammy-backports main restricted universe multiverse" >> /etc/apt/sources.list \
    && echo "deb http://security.ubuntu.com/ubuntu jammy-security main restricted universe multiverse" >> /etc/apt/sources.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        wget \
        git \
        unzip \
        build-essential \
        ca-certificates \
        gnupg \
        bash-completion \
        python3.10 \
        python3.10-venv \
        python3-pip \
    && update-alternatives --install /usr/bin/python python /usr/bin/python3.10 1 \
    && update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ── 2. uv ─────────────────────────────────────────────────────────────────────
RUN curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh

# ── 3. Temporal CLI ───────────────────────────────────────────────────────────
ARG TEMPORAL_CLI_VERSION=1.11.0
RUN curl -sSf https://temporal.download/cli.sh | sh -s -- --version "${TEMPORAL_CLI_VERSION}" \
    && ln -sf /root/.temporalio/bin/temporal /usr/local/bin/temporal

ENV PATH="${PATH}:/root/.temporalio/bin"

# ── 4. Webinar source ─────────────────────────────────────────────────────────
# Each module has an exercise/ and a completed solution/ subfolder.
COPY demo1-native-temporal-ai-agent/ /opt/workshop/demo1-native-temporal-ai-agent/
COPY demo2-human-in-the-loop/ /opt/workshop/demo2-human-in-the-loop/
COPY demo3-multi-agent/ /opt/workshop/demo3-multi-agent/

# ── 5. Python deps (exercise/ and solution/ each need their own) ───────────────
RUN for demo in demo1-native-temporal-ai-agent demo2-human-in-the-loop demo3-multi-agent; do \
        for variant in exercise solution; do \
            (cd "/opt/workshop/${demo}/${variant}" && uv sync); \
        done; \
    done

# ── 6. mitmproxy + CA cert ────────────────────────────────────────────────────
RUN python3 -m venv /opt/mitmproxy-venv \
    && /opt/mitmproxy-venv/bin/pip install --upgrade pip \
    && /opt/mitmproxy-venv/bin/pip install mitmproxy flask \
    && ln -sf /opt/mitmproxy-venv/bin/mitmdump /usr/local/bin/mitmdump

# Generate CA cert, trust it system-wide, and append to certifi bundles.
RUN mitmdump --listen-port 8889 --set block_global=false & \
    sleep 5 && kill %1 2>/dev/null || true; \
    cp /root/.mitmproxy/mitmproxy-ca-cert.pem \
       /usr/local/share/ca-certificates/mitmproxy-ca.crt \
    && update-ca-certificates \
    && MITM_CA=/root/.mitmproxy/mitmproxy-ca-cert.pem; \
    for demo in demo1-native-temporal-ai-agent demo2-human-in-the-loop demo3-multi-agent; do \
        for variant in exercise solution; do \
            bundle="/opt/workshop/${demo}/${variant}/.venv/lib/python3.10/site-packages/certifi/cacert.pem"; \
            [ -f "$bundle" ] && cat "$MITM_CA" >> "$bundle" && echo "Patched certifi in ${demo}/${variant}"; \
        done; \
    done

# ── 7. Network control panel ─────────────────────────────────────────────────
RUN mkdir -p /opt/proxy/static
COPY instruqt/docker/proxy/toggle_addon.py /opt/proxy/toggle_addon.py
COPY instruqt/docker/proxy/controlpanel.py /opt/proxy/controlpanel.py
COPY instruqt/docker/proxy/state.json      /opt/proxy/state.json
COPY instruqt/docker/proxy/static/         /opt/proxy/static/

# ── 8. code-server ───────────────────────────────────────────────────────────
RUN curl -fsSL https://code-server.dev/install.sh | sh \
    && mkdir -p /root/.local/share/code-server/User \
    && printf '{\n    "workbench.colorTheme": "Default Dark+",\n    "workbench.startupEditor": "none",\n    "security.workspace.trust.enabled": false,\n    "editor.fontSize": 14,\n    "editor.tabSize": 4,\n    "workbench.activityBar.visible": false\n}\n' \
       > /root/.local/share/code-server/User/settings.json

# ── 9. Shell environment ─────────────────────────────────────────────────────
RUN echo '' >> /etc/bash.bashrc \
    && echo '# Workshop environment' >> /etc/bash.bashrc \
    && echo 'export PATH=$PATH:/root/.temporalio/bin:/usr/local/bin' >> /etc/bash.bashrc \
    && echo 'export TEMPORAL_ADDRESS="127.0.0.1:7233"' >> /etc/bash.bashrc \
    && echo 'export PYTHONUNBUFFERED=1' >> /etc/bash.bashrc \
    && echo 'export HTTP_PROXY="http://127.0.0.1:8888"' >> /etc/bash.bashrc \
    && echo 'export HTTPS_PROXY="http://127.0.0.1:8888"' >> /etc/bash.bashrc \
    && echo 'export NO_PROXY="127.0.0.1,localhost"' >> /etc/bash.bashrc \
    && echo 'export SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt' >> /etc/bash.bashrc \
    && echo 'export REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt' >> /etc/bash.bashrc \
    && echo '[ -f /usr/share/bash-completion/bash_completion ] && . /usr/share/bash-completion/bash_completion' >> /etc/bash.bashrc

RUN echo '' >> /root/.bashrc \
    && echo '# Source workshop environment' >> /root/.bashrc \
    && echo '[ -f /etc/bash.bashrc ] && . /etc/bash.bashrc' >> /root/.bashrc

WORKDIR /root

# Keep PID 1 alive. This image had no CMD, so it inherited ubuntu:22.04's
# CMD ["/bin/bash"]; started without a TTY, bash reads EOF on stdin and exits
# immediately, so the container dies with status 0 before the tab proxy can
# reach any port. The failure mode is silent and misleading: every tab returns
# HTTP 572 while terraform, the track setup script and every challenge script
# all log success, because lifecycle scripts do not go through the proxy.
# `instruqt track test` passes for the same reason. Verified 2026-08-01 by
# running the image with no TTY and watching it exit 0 in under a second.
CMD ["sleep", "infinity"]
