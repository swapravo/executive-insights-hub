# Executive Insights Hub

Create a beautiful, premium, and highly interactive static dashboard for an FMCG/Food company's C-Suite (CEO, COO, CFO) using React, Tailwind CSS, and Recharts (or similar charting library).

Design Requirements:

- Use a modern, sleek aesthetic with a curated color palette (e.g., sleek dark mode with vibrant neon accents or a clean glassmorphism light theme).

- Include smooth micro-animations (e.g., hover effects, fade-in on scroll, chart loading animations, and smooth tab transitions).

- Make it completely static with realistic dummy data—do not connect to a real backend.

- Include a simple, beautifully styled login screen. Use hardcoded credentials (admin/admin) to bypass it.

Dashboard Structure & Features:

- Include a global filter bar at the top (Date Range, Location, Product Category) that visually "updates" the data.

- The main layout should use a sidebar or top navigation to switch between three role-specific views (Tabs):

1. CEO View (All Over / High-Level Strategy):

   - Key Metric Cards: Total Inventory Sold, Total Incoming Revenue, Overall Demand Growth.

   - Charts/Widgets: A pie or bar chart showing "Location that sells most", and a visually distinct list/table highlighting "Best vs. Worst Performing Products".

2. COO View (Day-to-Day Operations):

   - Key Metric Cards: Stockout Days, Warning Stocks (low inventory alerts), Returns & Cancellations.

   - Charts/Widgets: A line chart showing "Inventory Forecast" over time, and a trend chart showing "Demand Growth" by category.

3. CFO View (Finances):

   - Key Metric Cards: Average Unit Cost, Total Ad Spend, Return on Ad Spend (Sales / Ad Spend), User Base Growth.

   - Charts/Widgets: A revenue growth trendline (month-over-month), and a scatter plot or bar chart comparing Ad Spend vs. Sales performance.

Please ensure the layout feels expansive, intuitive, and uses appropriate UI components (cards, badges, tooltips) without overengineering. Focus on a "wow" factor first impression

This project was built with [Lovable](https://lovable.dev).

## Build with Lovable

Continue developing this project in the [Lovable editor](https://lovable.dev/projects/f6d24280-f88c-4f94-9d31-898ac77cda86).

- **Ship faster**: describe what you want to build and Lovable handles the code.
- **Stay in sync**: every change made in Lovable is committed straight to this repository.
- **Full ownership**: this code is yours. Push to `main` on GitHub and your changes sync back into Lovable, ready for your next prompt.

## Development

Prefer working locally? You need Node.js and npm — [install with nvm](https://github.com/nvm-sh/nvm#installing-and-updating).

```sh
git clone <this-repository-url>
cd <repository-name>
npm i
npm run dev
```
