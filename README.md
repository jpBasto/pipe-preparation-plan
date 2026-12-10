# 🎯 PIPE Preparation Plan - Visual Dependency Map

An interactive, single-page web application designed to help Agile Release Trains (ARTs) and Agile teams plan, visualize, and manage dependencies leading up to **Program Increment (PI) Planning** (SAFe framework).

## 🚀 Executable Example

[Launch the interactive PIPE Preparation Plan](https://jpbasto.github.io/pipe-preparation-plan/)

## 📋 Purpose

Preparing for a successful PIPE Planning event requires coordination across multiple roles, sprints, and organizational layers. This tool provides a structured **6-Sprint Visual Activity Map** divided into two primary swimlanes:

* **🎯 ART Layer:** Program-level activities led by Business Owners (BO), Product Management (PM), Release Train Engineers (RTE), and System Architects.
* **👥 Team Layer:** Team-level execution and refinement led by Scrum Masters (SM), Product Owners (PO), Tech Leads, and Developers.

By mapping activities across sprints and linking their inputs/outputs, teams can identify bottlenecks early, ensure backlog readiness, and verify that all prerequisites are met before PI Planning begins.

## 🚀 Basic Usage

Because this tool is built as a standalone HTML file with zero external dependencies, you can run it directly in any modern web browser or host it easily via GitHub Pages.

### 1. Getting Started

**Option A: Run Locally**
1. Download or clone this repository into a local folder.
2. Double-click `index.html` to open it in your browser (Chrome, Edge, Firefox, Safari).
3. The application loads with a default, pre-populated 6-sprint SAFe PI preparation template.

**Option B: Host on GitHub Pages**
1. Go to your repository **Settings** > **Pages**.
2. Under **Build and deployment**, set the source to **Deploy from a branch** and select your main branch (`/` root).
3. Once published, your team can access the interactive board directly via your GitHub Pages URL without downloading any files.

### 2. Exploring & Filtering

* **View Details:** Hover over any activity card to read its full description.
* **Trace Dependencies:** Click on an activity card to highlight its dependency chain:
  * **Blue Border:** Selected activity.
  * **Green Card:** Upstream dependencies (activities this task relies on).
  * **Red Card:** Downstream impacts (activities that depend on this task).
  * *Click the card again or click **Clear Selection** to reset.*
* **Filter by Role:** Use the role buttons in the top toolbar (`BO`, `PO`, `PM`, `Architect`, `RTE`, `SM`, `Tech Lead`, `Developers`) to isolate responsibilities for specific team members. You can toggle multiple roles at once.
* **Dependency Matrix:** Click **📊 Dependency Matrix** to view a full grid mapping all cross-activity dependencies.

### 3. Customizing Your Plan

* **Move Activities:** Drag and drop any card between sprints or across the **ART** and **Team** layers.
* **Edit Activities:** Hover over a card and click the **✏️ (Edit)** icon in the top-right corner to modify its title, description, assigned roles, key outcomes, or input/output dependencies.
* **Add Activities:** Click **➕ New Activity** to create custom tasks and assign them to a specific sprint and layer.

### 4. Saving & Loading Templates

Changes made in the browser are temporary until exported.

* **💾 Save to File:** Exports your current board configuration into a timestamped `.json` file.
* **📂 Load from File:** Import a previously saved `.json` file to restore your custom plan.
  * *Tip:* Use `PIPE_preparation-plan-EMPTY.json` if you want to start building a preparation plan from scratch, or `PIPE_preparation-AI generated data.json` to restore the default SAFe template.

## 📁 Included Files

* `index.html` — The complete, self-contained interactive web application (HTML/CSS/JS).
* `PIPE_preparation-AI generated data.json` — Default dataset containing standard SAFe PI preparation activities across 6 sprints.
* `PIPE_preparation-plan-EMPTY.json` — A blank 6-sprint template structure for creating custom plans from scratch.
