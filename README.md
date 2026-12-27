# Budget Helper

## Motivation

Tired of tediously categorizing my past expenses every couple months. Often it's a simple mapping to a category based on where I shop (e.g. Home Depot => Home Improvement).

## Development

### Dependencies

1. [docker engine](https://docs.docker.com/engine/install/)

### Running

**_Note: You need to be in the root directory of this project (e.g. via `cd budget_helper`)_**

```
CAT_FILE=/path/to/file
SOURCE_MAP=/path/to/sources.yml
IN_FOLDER=/path/to/input_files/
CAT_FILE=$CAT_FILE SOURCE_MAP=$SOURCE_MAP IN_FOLDER=$IN_FOLDER ./run.sh
```

You can also set the `LOG_LEVEL` env var to one of the
[python logging levels](https://docs.python.org/3/library/logging.html#logging-levels)
as a string, like so: `LOG_LEVEL='DEBUG'`.

### Checking and sorting a category file

After editing your merchant lists, check them without loading any bank files.
From the repository root, run the following commands to preview the sorted YAML.

```sh
docker build . -t budget_helper
docker run --rm -i budget_helper python src/budget_helper_bhass1/clean_categories.py - < categories.yml
```

With the Python dependencies installed locally, you can also write a new file.

```sh
python src/budget_helper_bhass1/clean_categories.py categories.yml -o categories.sorted.yml
```

The tool alphabetizes merchants within each category and keeps category order
because it breaks ties during matching. It reports invalid YAML, repeated
category keys and duplicate merchants within or across categories. Merchant
comparisons ignore case and collapse repeated spaces, so `Acme  Market` and
`ACME MARKET` conflict. Fix the reported lines before running the tool again.

The tool refuses to overwrite existing files. Review the output before using
it as your `CAT_FILE`, since rewriting YAML loses comments and custom formatting.

### Merging into an existing workbook

To merge newly categorized transactions into an existing monthly workbook
instead of writing a fresh file, pass `--merge-file`:

```
CAT_FILE=/path/to/file
SOURCE_MAP=/path/to/sources.yml
IN_FOLDER=/path/to/input_files/
CAT_FILE=$CAT_FILE SOURCE_MAP=$SOURCE_MAP IN_FOLDER=$IN_FOLDER \
  ./run.sh --merge-file /path/to/existing.xlsx
```

Only the month sheets (Jan..Dec) are considered, and only the tool columns
(`Source`, `TransactionDate`, `Description`, `Amount`, `BH_Category`) are
modified. Other sheets and other columns within month sheets are preserved.
For each month sheet with new transactions, you are prompted to add all of
them, review them one by one, or skip the sheet. A transaction is considered
already present (and skipped) when its source, date, description, and amount
already exist in the sheet.

### Testing

**_Note: You need to be in the root directory of this project (e.g. via `cd budget_helper`)_**

```
docker build . -t budget_helper
docker run -e LOG_LEVEL='DEBUG' --rm -it budget_helper pytest
```

### Architecture

![](./budgetHelper-Architecture.drawio.svg)

