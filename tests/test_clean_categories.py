import pytest
import yaml
from click.testing import CliRunner

from clean_categories import main


def test_sort_merchants_preserves_category_order_and_spelling():
  data = "Travel: [Zoo, 'café', ALDI, '101']\nFood: [Kroger Fuel, kroger]\n"
  runner = CliRunner()
  result = runner.invoke(main, ['-'], input=data)
  assert result.exit_code == 0, result.output
  assert list(yaml.safe_load(result.output).items()) == [
      ('Travel', ['101', 'ALDI', 'café', 'Zoo']),
      ('Food', ['kroger', 'Kroger Fuel'])]
  again = runner.invoke(main, ['-'], input=result.output)
  assert again.exit_code == 0
  assert again.output == result.output


def test_report_all_duplicates_without_writing_output(tmp_path):
  data = 'Food:\n- Acme  Store\n- ACME STORE\nOther:\n- acme store\n'
  output = tmp_path / 'clean.yml'
  result = CliRunner().invoke(main, ['-', '-o', str(output)], input=data)
  assert result.exit_code != 0
  assert 'Food (line 2)' in result.output
  assert 'Food (line 3)' in result.output
  assert 'Other (line 5)' in result.output
  assert not output.exists()


@pytest.mark.parametrize('data, message', [
    ('Shop: [a]\nShop: [b]', 'Duplicate category'),
    ('Shop: [oops', 'Invalid YAML'),
    ('Shop: [a]\n---\nShop: [b]', 'Invalid YAML'),
    ('', 'mapping'),
    ('[market]', 'mapping'),
    ('true: [market]', 'category'),
    ('Shop: market', 'list'),
    ('Shop: [123]', 'merchant'),
    ("Shop: ['  ']", 'merchant'),
    ('Shop: [!unknown market]', 'merchant'),
])
def test_reject_invalid_categories(data, message):
  result = CliRunner().invoke(main, ['-'], input=data)
  assert result.exit_code != 0
  assert message in result.output


def test_write_only_to_a_new_file(tmp_path):
  source = tmp_path / 'categories.yml'
  output = tmp_path / 'sorted.yml'
  data = 'Food: [Zoo, Aldi]\n'
  source.write_text(data)
  runner = CliRunner()
  result = runner.invoke(main, [str(source), '-o', str(output)])
  assert result.exit_code == 0, result.output
  assert yaml.safe_load(output.read_text()) == {'Food': ['Aldi', 'Zoo']}
  assert source.read_text() == data

  result = runner.invoke(main, [str(source), '-o', str(source)])
  assert result.exit_code != 0
  assert source.read_text() == data
