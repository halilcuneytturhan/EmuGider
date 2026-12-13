import '../utils/day.dart';
import 'category.dart';

/// Tek bir harcama kaydı. Tutar kuruş cinsinden tam sayıdır (ondalık hata
/// birikmesin diye `double` kullanılmaz).
class Expense {
  Expense({
    this.id,
    required this.name,
    required this.amountKurus,
    required this.spentAt,
    ExpenseCategory? category,
  }) : category = category ?? ExpenseCategory.guess(name);

  final int? id;
  final String name;
  final int amountKurus;

  /// Yerel saat.
  final DateTime spentAt;

  /// Verilmezse addan tahmin edilir.
  final ExpenseCategory category;

  /// Gruplama anahtarı: yerel takvim günü (`yyyy-MM-dd`).
  String get dayKey => Day.key(spentAt);

  Expense copyWith({
    String? name,
    int? amountKurus,
    DateTime? spentAt,
    ExpenseCategory? category,
  }) {
    return Expense(
      id: id,
      name: name ?? this.name,
      amountKurus: amountKurus ?? this.amountKurus,
      spentAt: spentAt ?? this.spentAt,
      category: category ?? this.category,
    );
  }

  Map<String, Object?> toRow() => {
    if (id != null) 'id': id,
    'name': name,
    'amount_kurus': amountKurus,
    'day': dayKey,
    'spent_at': spentAt.toIso8601String(),
    'category': category.key,
  };

  factory Expense.fromRow(Map<String, Object?> row) => Expense(
    id: row['id'] as int?,
    name: row['name'] as String,
    amountKurus: row['amount_kurus'] as int,
    spentAt: DateTime.parse(row['spent_at'] as String),
    category: row['category'] == null
        ? null
        : ExpenseCategory.fromKey(row['category'] as String),
  );

  @override
  bool operator ==(Object other) =>
      other is Expense &&
      other.id == id &&
      other.name == name &&
      other.amountKurus == amountKurus &&
      other.spentAt == spentAt &&
      other.category == category;

  @override
  int get hashCode => Object.hash(id, name, amountKurus, spentAt, category);
}
