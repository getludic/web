# AWS Lambda Web Adapter 0.9.0

Unmodified binaries of the
[AWS Lambda Web Adapter](https://github.com/awslabs/aws-lambda-web-adapter)
(Apache-2.0, see `LICENSE` and `NOTICE`). The `Dockerfile` copies the one for
the platform it builds.

They are stored here because the project publishes this version only on
public.ecr.aws, which limits anonymous downloads and made a deploy fail.

They come from this image:

    public.ecr.aws/awsguru/aws-lambda-adapter:0.9.0@sha256:1c31bf4102ca63ef2082534d7139c0bc5fbd36ea6648e4756e9b475ef3ed829c

To check them, run `shasum -a 256 -c SHA256SUMS` in this directory. To update
them, run this here with the new version, then update `SHA256SUMS` and this file:

    for arch in amd64 arm64; do
      echo "FROM public.ecr.aws/awsguru/aws-lambda-adapter:<version>" |
        docker buildx build --platform "linux/$arch" -o "type=local,dest=$arch" -
    done
