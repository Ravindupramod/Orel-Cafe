# Setup Instructions - Enterprise Video Analytics Design System

## 🚨 Node.js Required

To run `npm run dev`, you need to install Node.js first.

## 📥 Step 1: Install Node.js

1. **Download Node.js**: https://nodejs.org/
2. **Choose**: LTS (Long Term Support) version - recommended
3. **Install**: Run the installer and follow the wizard
4. **Verify**: After installation, restart your terminal and run:
   ```powershell
   node --version
   npm --version
   ```

## 🚀 Step 2: Install Dependencies

Once Node.js is installed:

```powershell
cd C:\Users\ravindup\Desktop\Caffe\design-system
npm install
```

This will install Vite (development server).

## ▶️ Step 3: Run Development Server

```powershell
npm run dev
```

This will:
- ✅ Start Vite dev server on http://localhost:3000
- ✅ Auto-open the dashboard in your browser
- ✅ Enable hot-reload (changes update instantly)
- ✅ Serve all 3 HTML pages

## 🌐 Access the Demos

Once running, navigate to:

- **Dashboard**: http://localhost:3000/
- **Components**: http://localhost:3000/components.html
- **Zone Drawing**: http://localhost:3000/zone-drawing.html

## 📦 Other Commands

```powershell
# Build for production
npm run build

# Preview production build
npm run preview
```

## ⚡ Why Vite?

- **Fast**: Lightning-fast hot module replacement (HMR)
- **Modern**: Uses native ES modules
- **Simple**: Zero config for basic projects
- **Multi-page**: Supports multiple HTML entry points

## 🔧 Project Structure

```
design-system/
├── package.json          # npm configuration
├── vite.config.js        # Vite configuration
├── index.html            # Main dashboard (entry point)
├── components.html       # Component library
├── zone-drawing.html     # Interactive demo
├── styles.css            # Global styles
├── README.md             # Documentation
└── node_modules/         # Dependencies (after npm install)
```

## 💡 Alternative: No npm Required

If you prefer not to use npm, you can still:

1. **Double-click** any HTML file to open in browser
2. **Or use Python** (if installed):
   ```powershell
   python -m http.server 8000
   ```

---

**Next Step**: Install Node.js from https://nodejs.org/
