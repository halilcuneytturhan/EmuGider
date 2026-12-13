import 'package:flutter/material.dart';

/// Harcama kategorisi. Veritabanında [key] olarak saklanır.
enum ExpenseCategory {
  food('yeme', 'Yeme-içme', Icons.restaurant_rounded, Color(0xFFE07A3F)),
  market('market', 'Market', Icons.shopping_basket_rounded, Color(0xFF0F6B5C)),
  transport(
    'ulasim',
    'Ulaşım',
    Icons.directions_bus_rounded,
    Color(0xFF3D6FB6),
  ),
  bills('fatura', 'Fatura', Icons.receipt_long_rounded, Color(0xFF7A5AB8)),
  health('saglik', 'Sağlık', Icons.medical_services_rounded, Color(0xFFC2457A)),
  fun('eglence', 'Eğlence', Icons.celebration_rounded, Color(0xFFD9A400)),
  shopping(
    'alisveris',
    'Alışveriş',
    Icons.shopping_bag_rounded,
    Color(0xFF2E9AA6),
  ),
  other('diger', 'Diğer', Icons.more_horiz_rounded, Color(0xFF8C8981));

  const ExpenseCategory(this.key, this.label, this.icon, this.color);

  final String key;
  final String label;
  final IconData icon;
  final Color color;

  static ExpenseCategory fromKey(String? key) => ExpenseCategory.values
      .firstWhere((c) => c.key == key, orElse: () => ExpenseCategory.other);

  static const Map<ExpenseCategory, List<String>> _keywords = {
    ExpenseCategory.food: [
      'kahve',
      'çay',
      'simit',
      'yemek',
      'döner',
      'pizza',
      'burger',
      'lahmacun',
      'kebap',
      'pide',
      'tost',
      'börek',
      'restoran',
      'lokanta',
      'kafe',
      'cafe',
      'starbucks',
      'kahvaltı',
      'öğle',
      'akşam yemeği',
      'tatlı',
      'dondurma',
      'cips',
      'çikolata',
      'su',
      'ayran',
      'kola',
      'meşrubat',
      'yemeksepeti',
      'getir yemek',
      'sandviç',
      'poğaça',
      'baklava',
    ],
    ExpenseCategory.market: [
      'market',
      'migros',
      'bim',
      'a101',
      'şok',
      'carrefour',
      'manav',
      'kasap',
      'fırın',
      'ekmek',
      'süt',
      'yumurta',
      'peynir',
      'meyve',
      'sebze',
      'bakkal',
      'getir',
      'deterjan',
    ],
    ExpenseCategory.transport: [
      'taksi',
      'uber',
      'bitaksi',
      'otobüs',
      'metro',
      'metrobüs',
      'dolmuş',
      'minibüs',
      'vapur',
      'marmaray',
      'istanbulkart',
      'akbil',
      'benzin',
      'mazot',
      'yakıt',
      'akaryakıt',
      'otopark',
      'köprü',
      'otoyol',
      'hgs',
      'ogs',
      'uçak',
      'bilet',
      'tren',
      'scooter',
      'martı',
    ],
    ExpenseCategory.bills: [
      'fatura',
      'elektrik',
      'doğalgaz',
      'su faturası',
      'internet',
      'telefon',
      'kira',
      'aidat',
      'turkcell',
      'vodafone',
      'türk telekom',
      'abonelik',
      'netflix',
      'spotify',
      'youtube',
      'icloud',
      'sigorta',
      'vergi',
    ],
    ExpenseCategory.health: [
      'ilaç',
      'eczane',
      'doktor',
      'hastane',
      'muayene',
      'diş',
      'vitamin',
      'gözlük',
      'tahlil',
      'spor salonu',
      'gym',
    ],
    ExpenseCategory.fun: [
      'sinema',
      'film',
      'konser',
      'tiyatro',
      'oyun',
      'steam',
      'playstation',
      'bar',
      'bira',
      'maç',
      'müze',
      'kitap',
      'tatil',
      'otel',
    ],
    ExpenseCategory.shopping: [
      'kıyafet',
      'tişört',
      'pantolon',
      'ayakkabı',
      'mont',
      'elbise',
      'trendyol',
      'hepsiburada',
      'amazon',
      'zara',
      'lcw',
      'kozmetik',
      'parfüm',
      'hediye',
      'berber',
      'kuaför',
      'telefon kılıfı',
      'kulaklık',
    ],
  };

  /// Harcama adından kategori tahmini. Bulamazsa [other].
  static ExpenseCategory guess(String name) {
    final text = ' ${turkishLower(name)} ';
    ExpenseCategory? best;
    var bestLength = 0;
    for (final entry in _keywords.entries) {
      for (final word in entry.value) {
        // Kelime başında eşleşme: "taksiye" → taksi, ama "su" "susam"a uymaz
        // diye kısa kelimelerde tam kelime aranır.
        final hit = word.length <= 3
            ? RegExp('[\\s]${RegExp.escape(word)}[\\s]').hasMatch(text)
            : text.contains(' $word');
        if (hit && word.length > bestLength) {
          best = entry.key;
          bestLength = word.length;
        }
      }
    }
    return best ?? ExpenseCategory.other;
  }

  static String turkishLower(String s) =>
      s.replaceAll('I', 'ı').replaceAll('İ', 'i').toLowerCase();
}
