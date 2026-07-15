# 🤖 A* Maze Solver Robot

[English](#english) | [العربية](#arabic)

---

<a name="english"></a>
## English Version

### 📝 Overview
This project implements the **A* (A-Star) pathfinding algorithm** to solve a procedurally generated maze in the **Webots** simulation environment. A differential-drive **E-puck** robot navigates the maze autonomously, following the optimal path calculated by A*.

The maze is generated randomly using a **Depth-First Search (DFS)** algorithm, ensuring a unique maze layout every time the simulation is run.

---

### ✨ Features
- ✅ **Random maze generation** (DFS) – different maze each run.
- ✅ **A* search algorithm** – finds the shortest path from start to goal.
- ✅ **Webots Supervisor API** – builds walls procedurally in the simulation.
- ✅ **GPS + heading-based motion control** – accurate turn-then-go movement.
- ✅ **Console output** – shows the generated maze and the path found.
- ✅ **Visual markers** – green circle for start, red circle for goal.

---

### 🛠️ Technologies Used
| Technology | Purpose |
|------------|---------|
| **Python** | Core programming language |
| **Webots** | Robot simulation environment |
| **A*** | Pathfinding algorithm |
| **DFS** | Maze generation |
| **Supervisor API** | World control in Webots |

---

### 📁 Project Structure
A-Star-Algorithm-Maze-Solver/
├── controllers/
│ └── maze_solver/
│ └── maze_solver.py
├── worlds/
│ └── maze_world.wbt
└── How To Run.txt


---

### 🧩 How to Run

#### Prerequisites
- **Webots** R2023b or newer installed.
- **Python 3.8+** (comes with Webots).

#### Steps
1. Open `worlds/maze_world.wbt` in Webots.
2. Ensure the robot has `DEF "robot"` and `supervisor = TRUE`.
3. Run the simulation (▶️).
4. The robot will:
   - Generate a random maze.
   - Solve it using A*.
   - Drive through the path step by step.

---

### 📊 Sample Console Output
[maze_solver] Generated maze (S = start, G = goal):

||||||||||||
|S||| ||||||||
|||||||||||_|
...
[maze_solver] A* path found: 27 cells, 26 steps.
[maze_solver] Reached cell (10, 10) (26/26)
[maze_solver] Goal reached! Maze solved.

---

### 🎥 Demo Video
[[Click Here]
](https://youtu.be/kxTI_WZKSds)
---

### 👨‍💻 Author
**Hayhat Tahir**  

---

### 📄 License
This project is licensed under the **MIT License** – feel free to use, modify, and distribute it with attribution.

---

<a name="arabic"></a>
## النسخة العربية

### 📝 نظرة عامة
هذا المشروع يطبق خوارزمية البحث **A*** (A-Star) لإيجاد أقصر مسار في متاهة مولّدة عشوائياً ضمن بيئة المحاكاة **Webots**. روبوت **E-puck** يتنقل في المتاهة بشكل ذاتي، متبعاً المسار الأمثل الذي تحسبه الخوارزمية.

يتم توليد المتاهة عشوائياً باستخدام خوارزمية **DFS** (البحث بالتعمق أولاً)، مما يضمن شكل مختلف للمتاهة في كل مرة تُشغل فيها المحاكاة.

---

### ✨ الميزات
- ✅ **توليد متاهة عشوائية** (DFS) – مختلفة في كل محاكاة.
- ✅ **خوارزمية A*** – تبحث عن أقصر مسار من البداية إلى النهاية.
- ✅ **Supervisor API في Webots** – يبني الجدران برمجياً.
- ✅ **تحكم حركي دقيق** باستخدام GPS و `get_heading()`.
- ✅ **طباعة المتاهة والمسار** في Console للتصحيح.
- ✅ **علامات مرئية** – دائرة خضراء للبداية، ودائرة حمراء للنهاية.

---

### 🛠️ التقنيات المستخدمة
| التقنية | الاستخدام |
|----------|-----------|
| **Python** | لغة البرمجة الأساسية |
| **Webots** | بيئة محاكاة الروبوتات |
| **A*** | خوارزمية البحث عن المسار |
| **DFS** | توليد المتاهة |
| **Supervisor API** | التحكم في عالم Webots |

---

### 📁 هيكل المشروع
A-Star-Algorithm-Maze-Solver/
├── controllers/
│ └── maze_solver/
│ └── maze_solver.py
├── worlds/
│ └── maze_world.wbt
└── How To Run.txt



---

### 🧩 كيفية التشغيل

#### المتطلبات
- تثبيت **Webots** (الإصدار R2023b أو أحدث).
- تثبيت **Python 3.8+** (مرفق مع Webots).

#### الخطوات
1. افتح ملف `worlds/maze_world.wbt` في Webots.
2. تأكد من أن الروبوت معرّف بـ `DEF "robot"` وخاصية `supervisor = TRUE`.
3. شغّل المحاكاة (▶️).
4. سيقوم الروبوت بـ:
   - توليد متاهة عشوائية.
   - حلها باستخدام A*.
   - التحرك عبر المسار خطوة بخطوة.

---

### 📊 مثال على مخرجات Console
[maze_solver] Generated maze (S = start, G = goal):

||||||||||||
|S||| ||||||||
|||||||||||_|
...
[maze_solver] A* path found: 27 cells, 26 steps.
[maze_solver] Reached cell (10, 10) (26/26)
[maze_solver] Goal reached! Maze solved.

---

### 🎥 فيديو توضيحي
[[اضغط هنا]
](https://youtu.be/kxTI_WZKSds)
---

### 👨‍💻 المؤلف
**هيهات طاهر**
---

### 📄 الترخيص
هذا المشروع مرخص تحت **رخصة MIT** – يمكنك استخدامه وتعديله بحرية مع الإشارة إلى المصدر.
