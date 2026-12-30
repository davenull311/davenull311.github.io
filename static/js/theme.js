// Apply the portfolio preference before the first paint on every entry page.
try {
  const theme = localStorage.getItem('portfolio-theme');
  if (theme === 'dark' || theme === 'light') document.documentElement.dataset.theme = theme;
} catch { /* Use the default palette. */ }
