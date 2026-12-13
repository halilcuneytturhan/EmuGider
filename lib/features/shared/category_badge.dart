import 'package:flutter/material.dart';

import '../../core/models/category.dart';

/// Kategorinin renkli yuvarlak ikonu.
class CategoryBadge extends StatelessWidget {
  const CategoryBadge(this.category, {super.key, this.size = 34});

  final ExpenseCategory category;
  final double size;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: category.color.withValues(alpha: 0.14),
        shape: BoxShape.circle,
      ),
      child: Icon(
        category.icon,
        size: size * 0.55,
        color: category.color,
        semanticLabel: category.label,
      ),
    );
  }
}
