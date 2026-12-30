# Release checklist

1. Update the package version, citation metadata, changelog and project metadata together.
2. Check the chapter catalog, section ranges, lesson imports, example links and output paths.
3. Run the unit tests and all chapters from the repository root. Compare numerical results with the preceding release and document changes.
4. Build and install the wheel in a clean target directory. Check the CLI and capstone.
5. Review staged files for private data, credentials, build products and caches. Preserve creator attribution and the MIT license.
6. Verify the archive opens and its README links resolve after extraction.
