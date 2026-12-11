# 🎯 PIPE Preparation Plan :: Visual Dependency Map for SAFe PI Planning

A **zero-dependency, single-file interactive dependency board** that helps Agile Release Trains (ARTs), Release Train Engineers (RTEs), Product Managers, and Agile teams coordinate the 6 sprints leading up to **SAFe Program Increment (PI) Planning**, with visual dependency tracing, timing/cycle conflict detection, drag-and-drop scheduling, and one-click **Jira CSV** & **JSON** export.

Just open `index.html` in any browser or host it on GitHub Pages :: no build step, no backend, and no setup required.

### ▶ [Launch the interactive PIPE Preparation Plan](https://jpbasto.github.io/pipe-preparation-plan/)

## 📋 Why Use It

Preparing for a successful PI Planning event requires coordination across multiple roles, sprints, and organizational layers. This tool provides a structured **6-Sprint Visual Activity Map** divided into two primary swimlanes:

* **🎯 ART Layer:** Program-level activities led by Business Owners (BO), Product Management (PM), Release Train Engineers (RTE), and System Architects.
* **👥 Team Layer:** Team-level execution and refinement led by Scrum Masters (SM), Product Owners (PO), Tech Leads, and Developers.

By mapping activities across sprints, tracing upstream/downstream links with visual connectors, and catching out-of-order or circular dependencies early, teams can eliminate bottlenecks, ensure backlog readiness, and walk into PI Planning aligned.

## 🚀 Basic Usage

Because this tool is built as a standalone HTML file with zero external dependencies, you can run it directly in any modern web browser or host it easily via GitHub Pages.

### 1. Getting Started

**Option A: Run Locally**
1. Download or clone this repository into a local folder.
2. Double-click `index.html` to open it in your browser (Chrome, Edge, Firefox, Safari).
3. The application loads with a default, pre-populated 6-sprint SAFe PI preparation template (or with your own plan, if you've used it before in this browser).

**Option B: Host on GitHub Pages**
1. Go to your repository **Settings** > **Pages**.
2. Under **Build and deployment**, set the source to **Deploy from a branch** and select your main branch (`/` root).
3. Once published, your team can access the interactive board directly via your GitHub Pages URL without downloading any files.

### 2. Exploring & Filtering

* **View Details:** Hover over any activity card (or move to it with the keyboard) to read its full description.
* **Trace Dependencies:** Click an activity card to highlight its dependencies and draw SVG connector arrows between linked cards:
  * **Blue Border:** Selected activity.
  * **Green Card & Arrow:** Activities it **needs** (upstream).
  * **Red Card & Arrow:** Activities that **use** its output (downstream).
  * **Amber Warning Badge:** Flags dependencies placed in a later sprint or circular dependency loops (dashed connector line).
  * A bar at the bottom of the screen explains the colours and shows how many of each there are.
  * *Click the card again, press **Esc**, or use the **×** in the bar to clear the selection.*
* **Search:** Type in the search box (or press **/**) to highlight matching activities. The rest are dimmed, and the box shows how many matched.
* **Filter by Role:** Use the high-contrast role buttons in the toolbar (`BO`, `PO`, `PM`, `Architect`, `RTE`, `SM`, `Tech Lead`, `Developers`) to show only the activities a role takes part in. You can turn on several roles at once.
* **Fold a Layer:** Click the **ART Layer** or **Team Layer** title to fold it away and focus on the other one.
* **Dependency Matrix:** Click **Dependency matrix** to see every dependency in one grid, grouped by sprint (with `⚠` markers for timing or cycle conflicts). Each activity has a short code such as `S2·A3` (Sprint 2, ART layer, 3rd card; `T` means Team layer). Click a row or a code to jump to that card.

### 3. Customizing Your Plan

* **Move Activities:** Drag and drop any card between sprints or across the **ART** and **Team** layers. A blue line shows exactly where it will land, so you can also reorder cards within a sprint. On a tablet or phone, **press and hold** a card until it lifts, then drag it.
* **Edit Activities:** **Double-click** any card (or click the blue **edit** button in its top-right corner) to change its title, description, roles, key outcomes, sprint, layer, and the activities it **needs** or is **used by**. Links are always kept on both activities.
* **Rename Sprints:** Hover over a sprint header and click its **edit** icon to customize the sprint name and subtitle.
* **Add Activities:** Click **New activity** to create an activity in a chosen sprint and layer, including its links. If something required is missing, the window points to it.
* **Delete Activities:** Use **Delete activity** at the bottom of the edit window. A notice lets you **Undo** for a few seconds.
* **Undo & Redo:** Use the **Undo** / **Redo** buttons in the toolbar (or press **Ctrl/Cmd+Z** and **Ctrl/Cmd+Y**) to step backward or forward through moves, edits, renames, and deletions.

### 4. Exporting, Importing & Saving

Your plan is **saved automatically in your browser** after every change, so closing the tab or reloading the page doesn't lose your work. To share a plan, move it to Jira, or keep a copy:

* **New plan:** Starts an empty plan with the same six sprints. Can be undone.
* **Export → JSON:** Downloads the full plan as a timestamped `.json` file you can reload later.
* **Export → Jira:** Downloads a Jira-ready `.csv` file with `Issue ID`, `Summary`, `Description`, `Sprint`, `Components` (layer), `Labels` (roles), and `Link "is blocked by"` columns for Jira's CSV Importer.
* **Load** *(Import)*: Opens a `.json` plan. Can be undone if you loaded the wrong file.
  * *Tip:* Load `PIPE_preparation-sample-plan.json` to restore the default SAFe template.
* **Not saved to a file:** Appears in the toolbar when you have changes that aren't in a file yet.
* **Discard changes:** Next to that notice. Throws away your changes and goes back to the last JSON file you exported or loaded (or to the default template if you haven't used a file yet). This can be undone too.

> Browser saving is per browser and per device. Use **Export → JSON** to move a plan to another computer or share it with your team.

### 5. Appearance & Printing

* **Dark Mode:** Use the moon/sun button at the top right to switch between light and dark mode. Your choice is remembered.
* **Print:** Click **Print** to print the board or save it as a PDF. It always prints in light colours, on A3 landscape. Folded layers and role filters are respected, so you can print just one layer or one role.

### 6. Keyboard Shortcuts

| Key | Action |
|-----|--------|
| **Tab** | Move between cards and buttons |
| **Enter** or **Space** | Select the focused card |
| **/** | Jump to the search box |
| **Ctrl/Cmd + Z** | Undo last change |
| **Ctrl/Cmd + Y** / **Ctrl/Cmd + Shift + Z** | Redo change |
| **Esc** | Close a window/menu, clear the search, or clear the selection |

While a window is open, **Tab** stays inside it, and closing it returns you to where you were.

## 🧪 Tests

Browser tests in the `tests/` folder check the main features (saving, undo, editing, search, filters, the matrix and more). They run automatically on GitHub for every pull request. To run them yourself:

```bash
pip install -r tests/requirements.txt
python -m playwright install chromium
pytest tests
```

## 📁 Included Files

* `index.html`: The complete, self-contained interactive web application (HTML/CSS/JS).
* `PIPE_preparation-sample-plan.json`: Default dataset containing standard SAFe PI preparation activities across 6 sprints.
* `PIPE_preparation-plan-EMPTY.json`: A blank 6-sprint template structure for creating custom plans from scratch.
* `tests/`: Automated browser tests.
* `.github/workflows/tests.yml`: Runs the tests on GitHub.
