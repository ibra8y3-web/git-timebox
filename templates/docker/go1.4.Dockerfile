FROM golang:1.4
WORKDIR /go/src/app
COPY . .
RUN go get ./...
CMD ["app"]
