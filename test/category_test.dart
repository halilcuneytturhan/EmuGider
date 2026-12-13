import 'package:emugider/core/models/category.dart';
import 'package:flutter_test/flutter_test.dart';

import 'helpers.dart';

void main() {
  test('addan kategori tahmini', () {
    expect(ExpenseCategory.guess('Kahve'), ExpenseCategory.food);
    expect(ExpenseCategory.guess('Taksiye'), ExpenseCategory.transport);
    expect(ExpenseCategory.guess('Migros alışverişi'), ExpenseCategory.market);
    expect(ExpenseCategory.guess('İlaç'), ExpenseCategory.health);
    expect(ExpenseCategory.guess('Elektrik faturası'), ExpenseCategory.bills);
    expect(ExpenseCategory.guess('Susam'), ExpenseCategory.other);
    expect(ExpenseCategory.guess('Harcama'), ExpenseCategory.other);
  });

  test('ayın kategori toplamları', () async {
    final state = await createTestState(FakeClock(DateTime(2026, 11, 9, 9)));
    await state.addFromText('kahve 80');
    await state.addFromText('simit 20');
    await state.addFromText('taksi 250');
    final totals = await state.monthCategoryTotals(2026, 11);
    expect(totals[ExpenseCategory.food], 10000);
    expect(totals[ExpenseCategory.transport], 25000);
  });
}
