from web import create_app

app = create_app()


def main():
    app.run(ssl_context="adhoc")


if __name__ == "__main__":
    main()
