# Test Site

A test copy, not the published site. It follows the live site's public files, checked every 20 minutes, so new bulletins show up here soon after they go live.

To try a change, push a branch named `try` with an `overlay/` folder holding only the built files the change touches (`python3 overlay.py make <changed dist> <main dist> overlay`). See `.github/workflows/refresh.yml`. Delete `try` to go back to a plain copy.
