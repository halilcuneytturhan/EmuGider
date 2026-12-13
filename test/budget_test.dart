import 'package:flutter_test/flutter_test.dart';

import 'helpers.dart';

void main() {
  test('bütçe saklanır, ay toplamı ve oran hesaplanır', () async {
    final clock = FakeClock(DateTime(2026, 11, 20, 9));
    final state = await createTestState(clock);
    expect(state.budgetKurus, isNull);
    expect(state.budgetUsage, isNull);

    await state.setBudget(1000 * 100);
    await state.add(
      name: 'Kira',
      amountKurus: 300 * 100,
      at: DateTime(2026, 11, 2),
    );
    await state.add(
      name: 'Geçen ay',
      amountKurus: 999 * 100,
      at: DateTime(2026, 10, 30),
    );
    await state.addFromText('kahve 100');

    expect(state.monthTotal, 400 * 100);
    expect(state.budgetUsage, closeTo(0.4, 1e-9));

    // Yeniden yüklenince ayar veritabanından okunur.
    await state.load();
    expect(state.budgetKurus, 1000 * 100);

    await state.setBudget(null);
    await state.load();
    expect(state.budgetKurus, isNull);
  });
}
