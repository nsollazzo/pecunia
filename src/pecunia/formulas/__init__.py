"""Pure, type-strict financial formulas.

Every public function in this package:

* takes :class:`decimal.Decimal` inputs (never ``float``);
* returns :class:`decimal.Decimal`;
* performs no IO and holds no state.

CLI commands in :mod:`pecunia.cli` are thin wrappers around these functions.
"""
