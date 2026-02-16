# Usage Examples - Voice Expense Tracker

Real-world examples of how to use your expense tracker.

## 📝 Logging Expenses

### Voice Messages (Recommended)

**Simple amounts:**
```
🎤 "3 euros cigarettes"
   → ✓ €3.00 — Cigarettes — cigarettes
      16 Feb 2025, 14:32

🎤 "coffee 2.50"
   → ✓ €2.50 — Food & Drinks — coffee
      16 Feb 2025, 15:10

🎤 "fifteen euros taxi"
   → ✓ €15.00 — Transport — taxi
      16 Feb 2025, 18:45
```

**Natural language:**
```
🎤 "grabbed lunch for eight fifty"
   → ✓ €8.50 — Food & Drinks — lunch

🎤 "spent about twenty on groceries"
   → ✓ €20.00 — Food & Drinks — groceries

🎤 "Netflix subscription ten euros"
   → ✓ €10.00 — Subscriptions — Netflix subscription
```

**Slovak language:**
```
🎤 "káva dva eurá"
   → ✓ €2.00 — Food & Drinks — káva

🎤 "cigarety tri eurá"
   → ✓ €3.00 — Cigarettes — cigarety

🎤 "taxi pätnásť eur"
   → ✓ €15.00 — Transport — taxi
```

### Text Messages (Fallback)

```
💬 3 euros cigarettes
💬 coffee 2.50
💬 taxi 15
💬 grabbed smokes for three fifty
```

## 🔍 Querying Expenses

### Today & Recent

```
🎤 "how much today?"
   → 📊 Today's Expenses
      Total: €45.50
      Count: 8 expenses

🎤 "expenses yesterday"
   → 📊 Yesterday
      Total: €32.00
      Count: 6 expenses

🎤 "show last 5 expenses"
   → 📊 Recent Expenses
      • €3.00 — Cigarettes — cigarettes (16 Feb, 14:32)
      • €2.50 — Food & Drinks — coffee (16 Feb, 15:10)
      ...
```

### Weeks & Months

```
🎤 "last week total"
   → 📊 Last Week
      Total: €187.50
      Count: 35 expenses

🎤 "this month expenses"
   → 📊 This Month
      Total: €456.80
      Count: 89 expenses

🎤 "last month total"
   → 📊 Last Month (January 2025)
      Total: €523.40
      Count: 102 expenses
```

### Specific Months (Any Year!)

```
🎤 "how much in march?"
   → 📊 March 2025
      Total: €0.00
      Count: 0 expenses
      (Future month - no data yet)

🎤 "march 2024 expenses"
   → 📊 March 2024
      Total: €412.30
      Count: 78 expenses

🎤 "show me june 2023"
   → 📊 June 2023
      Total: €389.20
      Count: 71 expenses

🎤 "december 2022"
   → 📊 December 2022
      Total: €645.90
      Count: 112 expenses
```

### Years

```
🎤 "this year total"
   → 📊 This Year (2025)
      Total: €856.30
      Count: 167 expenses

🎤 "last year expenses"
   → 📊 Last Year (2024)
      Total: €5,234.80
      Count: 1,024 expenses

🎤 "how much in 2023?"
   → 📊 2023
      Total: €4,891.20
      Count: 956 expenses
```

### Category-Specific

```
🎤 "cigarettes this month"
   → 📊 Cigarettes — This Month
      Total: €93.00
      Count: 31 expenses
      Average: €3.00/expense

🎤 "how much on cigarettes last year?"
   → 📊 Cigarettes — Last Year (2024)
      Total: €1,095.00
      Count: 365 expenses

🎤 "transport in march 2024"
   → 📊 Transport — March 2024
      Total: €78.50
      Count: 12 expenses

🎤 "food last month"
   → 📊 Food & Drinks — Last Month
      Total: €234.60
      Count: 45 expenses
```

### Top Categories

```
🎤 "top categories this month"
   → 📊 Top Categories — This Month
      1. Food & Drinks: €234.60 (45 expenses)
      2. Transport: €98.40 (18 expenses)
      3. Cigarettes: €93.00 (31 expenses)
      Total: €456.80

🎤 "top spending last year"
   → 📊 Top Categories — Last Year
      1. Food & Drinks: €1,876.30 (342 expenses)
      2. Cigarettes: €1,095.00 (365 expenses)
      3. Housing: €900.00 (12 expenses)
      4. Transport: €654.20 (87 expenses)
      5. Subscriptions: €540.00 (54 expenses)
      Total: €5,234.80
```

## 🤖 Bot Commands

```
/start
→ Welcome message with instructions

/help
→ List of example phrases

/today
→ 📊 Today's Expenses
   Total: €45.50
   Count: 8 expenses

/week
→ 📊 This Week's Expenses
   Total: €187.50
   Count: 35 expenses

/weekly
→ 📊 Last 7 Days
   Total: €215.80
   Count: 42 expenses

   Top categories:
   • Food & Drinks: €98.30
   • Cigarettes: €63.00
   • Transport: €54.50

/month
→ 📊 This Month's Expenses
   Total: €456.80
   Count: 89 expenses

/last
→ Shows last 5 expenses with details

/delete
→ ✓ Deleted the most recent expense

/export
→ 📊 Exported 1024 expenses
   [Sends CSV file]
```

## 🇸🇰 Slovak Examples

```
🎤 "koľko som minul dnes?"
   → Today's total

🎤 "výdavky za minulý mesiac"
   → Last month total

🎤 "koľko som minul na cigarety tento rok?"
   → Cigarettes this year

🎤 "ukáž mi výdavky za marec 2024"
   → March 2024 expenses
```

## 💡 Pro Tips

**Be specific for better categorization:**
- ❌ "3 euros" → May default to "Other"
- ✅ "3 euros cigarettes" → Correctly categorized

**Natural language works:**
- "grabbed coffee for two fifty"
- "spent about fifteen on lunch"
- "taxi ride was twelve euros"

**Month names work in both languages:**
- English: "march", "june", "december"
- Slovak: "marec", "jún", "december"

**Combine category + time:**
- "cigarettes last year"
- "transport this month"
- "food in march 2024"

**Use commands for quick summaries:**
- `/today` - fastest way to check today
- `/week` - current week overview
- `/monthly` - current month overview

## 🎯 Common Scenarios

**Daily tracking:**
```
Morning: 🎤 "coffee 2.50"
Lunch:   🎤 "lunch 8 euros"
Evening: 🎤 "cigarettes 3 euros"
Night:   💬 /today
```

**Monthly review:**
```
🎤 "this month total"
🎤 "top categories this month"
🎤 "cigarettes this month"
💬 /export  → Download CSV
```

**Year-end analysis:**
```
🎤 "last year total"
🎤 "top categories last year"
🎤 "cigarettes last year"
Compare months in Excel using /export
```

**Budget checking:**
```
🎤 "cigarettes this month"
   → Check if over budget
🎤 "food this week"
   → Track weekly food spending
```

Happy tracking! 💰
