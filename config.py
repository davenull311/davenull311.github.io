"""Public portfolio details shared by the templates and downloadable vCard."""


class Config:
    # Keep numbers in international format for call, text and address-book links.
    NAME = "Dave Null"
    ROLE = "Linux Systems Engineer"
    LOCATION = "Knoxville, TN"
    PHONE = "+17175126904"
    PHONE_LABEL = "(717) 512-6904"
    EMAIL = "Dave@DaveNull311.com"
    ALTERNATE_EMAIL = "davenull311@gmail.com"
    SITE_URL = "https://davenull311.github.io/"
    REPOSITORY = "https://github.com/davenull311/davenull311.github.io"

    # Each tuple supplies an accessible name, a local PNG basename and a URL.
    PROFILES = (
        ("GitHub", "github", "https://github.com/davenull311"),
        ("LinkedIn", "linkedin", "https://www.linkedin.com/in/davenull/"),
        ("X", "x-twitter", "https://x.com/davenull311"),
        ("DEV Community", "devto", "https://dev.to/davenull311"),
        ("Stack Overflow", "stack-overflow", "https://stackoverflow.com/users/9586535/dave"),
        ("Figma", "figma", "https://www.figma.com/@davenull"),
    )
