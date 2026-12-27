"""Validate a category map and sort each list of merchants."""

import re
from pathlib import Path

import click
import yaml
from yaml.resolver import BaseResolver


def _name(node, kind):
  if (not isinstance(node, yaml.ScalarNode) or
      node.tag != BaseResolver.DEFAULT_SCALAR_TAG or not node.value.strip()):
    raise ValueError(
        f'Expected a non-empty {kind} string on line {node.start_mark.line + 1}')
  return node.value


def _merchant_key(name):
  # Match the case and space handling in ExpenseCategorizer._find_best_match.
  return re.sub(' +', ' ', name.lower())


def clean_categories(stream):
  # Inspect the nodes before a dict can silently discard duplicate keys.
  root = yaml.compose(stream, Loader=yaml.SafeLoader)
  if (not isinstance(root, yaml.MappingNode) or
      root.tag != BaseResolver.DEFAULT_MAPPING_TAG or not root.value):
    raise ValueError('Expected a non-empty mapping of categories to merchant lists')

  categories = {}
  seen = {}
  duplicates = []
  for key, items in root.value:
    category = _name(key, 'category')
    if category in categories:
      raise ValueError(
          f'Duplicate category {category!r} on line {key.start_mark.line + 1}')
    if (not isinstance(items, yaml.SequenceNode) or
        items.tag != BaseResolver.DEFAULT_SEQUENCE_TAG):
      raise ValueError(
          f'Expected a merchant list for {category!r} on line {items.start_mark.line + 1}')

    merchants = []
    for item in items.value:
      merchant = _name(item, 'merchant')
      normalized = _merchant_key(merchant)
      location = f'{category} (line {item.start_mark.line + 1})'
      if normalized in seen:
        duplicates.append(
            f'Duplicate merchant {merchant!r} in {location}, first in {seen[normalized]}')
      else:
        seen[normalized] = location
      merchants.append(merchant)
    categories[category] = sorted(merchants, key=_merchant_key)

  if duplicates:
    raise ValueError('\n'.join(duplicates))
  return categories


@click.command()
@click.argument('category_map', type=click.File('rb'))
@click.option('-o', '--output', type=click.Path(dir_okay=False, path_type=Path),
              help='Write to a new file instead of standard output.')
def main(category_map, output):
  """Check CATEGORY_MAP and alphabetize merchants. Use - to read from stdin."""
  try:
    categories = clean_categories(category_map)
  except yaml.YAMLError as error:
    raise click.ClickException(f'Invalid YAML: {error}') from error
  except ValueError as error:
    raise click.ClickException(str(error)) from error

  # The first category wins ties, so keep the original category order.
  text = yaml.safe_dump(categories, sort_keys=False, allow_unicode=True)
  if output is None:
    click.echo(text, nl=False)
  else:
    try:
      with output.open('x', encoding='utf-8') as file:
        file.write(text)
    except OSError as error:
      raise click.ClickException(str(error)) from error


if __name__ == '__main__':
  main()
