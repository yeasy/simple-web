# simple-web

See which backend answered a request. Each visit shows the TCP client's IP
address, the server's local IP address and a count for that pair. Behind a load
balancer the client address is usually the proxy. Refresh the page to compare
backends. Each container keeps its own counts.

## Run a release

Download the Linux archive matching your Docker host from
[Releases](https://github.com/yeasy/simple-web/releases), along with
`SHA256SUMS`. Use `arm64` on Apple silicon and `amd64` on Intel or AMD.
For example, on an ARM64 host with the v1.0.0 release:

```sh
grep 'simple-web-linux-arm64.tar.gz$' SHA256SUMS | shasum -a 256 -c -
docker load -i simple-web-linux-arm64.tar.gz
docker run --rm -p 127.0.0.1:8080:80 yeasy/simple-web:v1.0.0
```

## Build from source

The [Docker Hub `latest` tag](https://hub.docker.com/r/yeasy/simple-web/tags)
is a legacy Linux amd64 image from 2018. Build this checkout for the Python
3.12 version with a health check.

```sh
docker build -t simple-web-local .
docker run --rm -p 127.0.0.1:8080:80 simple-web-local
```

Open [the visit counter](http://127.0.0.1:8080/) in your browser. Try the
following from a second terminal.

```sh
curl -fsS http://127.0.0.1:8080/healthz
curl -fsS http://127.0.0.1:8080/
```

Only `GET /` and `GET /index.html` record visits. Use `/healthz` for probes.
It returns `ok`. A `HEAD` request also leaves the count unchanged.

The page shows previous visitors' addresses. Run this demo on a trusted
network. History lives in `pickle_data.txt` in the working directory and is
lost when the container is removed. Only reuse a history file you trust.

## Run without Docker

With Python 3.12, run the tests and start a local instance from the checkout.

```sh
python3 -m unittest -v
python3 index.py 127.0.0.1 8080
```

The two optional arguments are the bind address and port. The defaults are
`0.0.0.0` and `80`.
