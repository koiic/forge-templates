# Add a command to a CLI

1. Write the logic as a plain function in its own module, as `text.py` does. It takes values and
   returns values: no printing, no exiting.
2. Add a function with `@app.command()` to `cli.py`. Its docstring becomes the help text.
3. Follow what `count` does:
   - results to stdout, errors and logs to stderr
   - `raise typer.Exit(1)` after a clear message when something expected goes wrong
   - `--json` if scripts will read the output
4. Test the logic directly, and the command through `CliRunner`, including a failure.

Add configuration as a field in `settings.py`. It can then be set with an environment variable that
starts with your package name in capitals, such as `MY_APP_LOG_LEVEL`.
