import 'dart:io';

import 'package:emugider/core/models/category.dart';
import 'package:emugider/core/services/app_database.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

void main() {
  test('3. sürümden yükseltmede eski harcamalara kategori yazılır', () async {
    sqfliteFfiInit();
    final factory = databaseFactoryFfiNoIsolate;
    // Bellek içi veritabanı kapanınca silinir; geçici dosya kullanılır.
    final dir = await Directory.systemTemp.createTemp('emugider_v4');
    final path = '${dir.path}/test.db';
    final old = await factory.openDatabase(
      path,
      options: OpenDatabaseOptions(
        version: 3,
        onCreate: (db, _) async {
          await db.execute(
            'CREATE TABLE expenses (id INTEGER PRIMARY KEY AUTOINCREMENT, '
            'name TEXT NOT NULL, amount_kurus INTEGER NOT NULL, '
            'day TEXT NOT NULL, spent_at TEXT NOT NULL)',
          );
          await db.execute(
            'CREATE TABLE favorites (id INTEGER PRIMARY KEY AUTOINCREMENT, '
            'name TEXT NOT NULL, amount_kurus INTEGER NOT NULL)',
          );
          await db.execute(
            'CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)',
          );
          await db.insert('expenses', {
            'name': 'Taksi',
            'amount_kurus': 25000,
            'day': '2026-11-09',
            'spent_at': '2026-11-09T08:00:00.000',
          });
        },
      ),
    );
    await old.close();

    final db = await AppDatabase.open(factory: factory, path: path);
    final rows = await db.expensesOn('2026-11-09');
    expect(rows.single.category, ExpenseCategory.transport);
    final raw = await db.db.query('expenses', columns: ['category']);
    expect(raw.single['category'], 'ulasim');
    await db.close();
    await dir.delete(recursive: true);
  });
}
