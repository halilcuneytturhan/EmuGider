import 'package:flutter/material.dart';

import '../../app/app_scope.dart';
import '../../app/theme/app_palette.dart';
import '../../app/theme/app_text.dart';
import '../../core/utils/day.dart';
import '../../core/utils/money.dart';
import '../../core/widgets/common.dart' show AppCard;

/// Aylık bütçe durumu: kalan tutar ve ilerleme çubuğu. Bütçe yoksa çizilmez.
class BudgetCard extends StatelessWidget {
  const BudgetCard({super.key});

  static const Color warning = Color(0xFFD98A1E);

  @override
  Widget build(BuildContext context) {
    final state = AppScope.of(context).state;
    final budget = state.budgetKurus;
    final usage = state.budgetUsage;
    if (budget == null || usage == null) return const SizedBox.shrink();
    final spent = state.monthTotal;
    final left = budget - spent;
    final over = left < 0;
    final p = context.palette;
    final color = over
        ? p.danger
        : usage >= 0.8
        ? warning
        : p.green;
    final today = state.today;
    final daysLeft = Day.daysInMonth(today.year, today.month) - today.day + 1;
    final String caption;
    if (over) {
      caption = 'Bütçeyi ${Money.format(-left)} aştın.';
    } else {
      caption =
          'Ayın bitmesine $daysLeft gün var, günde '
          '${Money.format(left ~/ daysLeft)} harcayabilirsin.';
    }
    return AppCard(
      key: const Key('budgetCard'),
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  over ? 'Bütçe aşıldı' : 'Bütçeden kalan',
                  style: context.text.bodyStrong.copyWith(
                    color: over ? p.danger : p.textSecondary,
                  ),
                ),
              ),
              Text(
                over ? '−${Money.format(-left)}' : Money.format(left),
                style: context.text.heading.copyWith(color: color),
              ),
            ],
          ),
          const SizedBox(height: 10),
          ClipRRect(
            borderRadius: BorderRadius.circular(5),
            child: LinearProgressIndicator(
              value: usage.clamp(0, 1).toDouble(),
              minHeight: 10,
              color: color,
              backgroundColor: p.divider,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            '${Money.format(spent)} / ${Money.format(budget)}  ·  $caption',
            style: context.text.small.copyWith(color: p.textSecondary),
          ),
        ],
      ),
    );
  }
}
