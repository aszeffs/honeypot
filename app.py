from honeypot_dashboard import HOST_ONLY_BIND_ADDRESS, create_app


app = create_app()


if __name__ == "__main__":
    app.run(host=HOST_ONLY_BIND_ADDRESS, port=8080, debug=False)
