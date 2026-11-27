using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Esoteric Ebb — Русификатор (RU)")]
[assembly: AssemblyProduct("Esoteric Ebb Russian Localization")]
[assembly: AssemblyVersion("1.0.0.0")]

namespace EsotericEbbRuSetup
{
    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new SetupForm());
        }
    }

    public sealed class SetupForm : Form
    {
        private readonly TextBox _pathBox;
        private readonly Label _statusLabel;
        private readonly Button _browseButton;
        private readonly Button _installButton;
        private readonly Button _uninstallButton;
        private readonly Button _closeButton;
        private readonly TextBox _logBox;

        public SetupForm()
        {
            Text = "Esoteric Ebb — Установщик русификатора (RU)";
            ClientSize = new Size(580, 390);
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            Font = new Font("Segoe UI", 9.5f);
            BackColor = Color.FromArgb(246, 248, 250);

            var titleLabel = new Label
            {
                Text = "Esoteric Ebb — Русская локализация (RU)",
                Font = new Font("Segoe UI", 13f, FontStyle.Bold),
                ForeColor = Color.FromArgb(24, 34, 48),
                Location = new Point(20, 16),
                AutoSize = true
            };

            var subtitleLabel = new Label
            {
                Text = "Установщик копирует файлы перевода в папку Localization\\Russian и не изменяет папку Official.",
                ForeColor = Color.FromArgb(75, 85, 99),
                Location = new Point(20, 46),
                Size = new Size(540, 22)
            };

            var pathLabel = new Label
            {
                Text = "Папка с игрой Esoteric Ebb:",
                Location = new Point(20, 82),
                AutoSize = true
            };

            _pathBox = new TextBox
            {
                Location = new Point(20, 106),
                Size = new Size(445, 25)
            };
            _pathBox.TextChanged += delegate { RefreshStatus(); };

            _browseButton = new Button
            {
                Text = "Обзор...",
                Location = new Point(473, 104),
                Size = new Size(87, 27)
            };
            _browseButton.Click += OnBrowseClick;

            _statusLabel = new Label
            {
                Location = new Point(20, 140),
                Size = new Size(540, 42),
                ForeColor = Color.FromArgb(55, 65, 81)
            };

            _logBox = new TextBox
            {
                Location = new Point(20, 188),
                Size = new Size(540, 134),
                Multiline = true,
                ReadOnly = true,
                ScrollBars = ScrollBars.Vertical,
                BackColor = Color.White,
                Font = new Font("Consolas", 8.5f)
            };

            _installButton = new Button
            {
                Text = "Установить",
                Location = new Point(20, 338),
                Size = new Size(175, 34),
                BackColor = Color.FromArgb(30, 111, 217),
                ForeColor = Color.White,
                FlatStyle = FlatStyle.Flat
            };
            _installButton.FlatAppearance.BorderSize = 0;
            _installButton.Click += OnInstallClick;

            _uninstallButton = new Button
            {
                Text = "Удалить русификатор",
                Location = new Point(205, 338),
                Size = new Size(175, 34)
            };
            _uninstallButton.Click += OnUninstallClick;

            _closeButton = new Button
            {
                Text = "Закрыть",
                Location = new Point(455, 338),
                Size = new Size(105, 34)
            };
            _closeButton.Click += delegate { Close(); };

            Controls.AddRange(new Control[]
            {
                titleLabel, subtitleLabel, pathLabel,
                _pathBox, _browseButton, _statusLabel, _logBox,
                _installButton, _uninstallButton, _closeButton
            });

            string detected = DetectGameDirectory();
            if (!string.IsNullOrEmpty(detected))
            {
                _pathBox.Text = detected;
                AppendLog("Автоматически найдена игра: " + detected);
            }
            else
            {
                AppendLog("Папка игры не найдена автоматически. Выберите её вручную через «Обзор...».");
            }

            RefreshStatus();
        }

        private void AppendLog(string message)
        {
            if (_logBox.TextLength > 0)
            {
                _logBox.AppendText(Environment.NewLine);
            }
            _logBox.AppendText(message);
        }

        private static string GetLocalizationDir(string gameDir)
        {
            return Path.Combine(gameDir, "Esoteric Ebb_Data", "StreamingAssets", "Localization");
        }

        private void RefreshStatus()
        {
            string gameDir = (_pathBox.Text ?? string.Empty).Trim();
            string dataDir = string.IsNullOrEmpty(gameDir) ? string.Empty : Path.Combine(gameDir, "Esoteric Ebb_Data");
            string locDir = string.IsNullOrEmpty(gameDir) ? string.Empty : GetLocalizationDir(gameDir);
            string officialDir = string.IsNullOrEmpty(locDir) ? string.Empty : Path.Combine(locDir, "Official");
            string russianDir = string.IsNullOrEmpty(locDir) ? string.Empty : Path.Combine(locDir, "Russian");

            if (string.IsNullOrEmpty(gameDir) || !Directory.Exists(gameDir) || !Directory.Exists(dataDir))
            {
                _statusLabel.ForeColor = Color.FromArgb(180, 40, 40);
                _statusLabel.Text = "Укажите корневую папку игры (внутри должна быть папка Esoteric Ebb_Data).";
                _installButton.Enabled = false;
                _uninstallButton.Enabled = false;
                return;
            }

            if (!Directory.Exists(officialDir))
            {
                _statusLabel.ForeColor = Color.FromArgb(180, 95, 0);
                _statusLabel.Text = "Папка Localization\\Official не найдена. В Steam включите ветку localization / обновление 1.3+ (Свойства -> Бета-версии).";
                _installButton.Enabled = false;
                _uninstallButton.Enabled = Directory.Exists(russianDir);
                return;
            }

            _installButton.Enabled = true;
            if (Directory.Exists(russianDir))
            {
                _statusLabel.ForeColor = Color.FromArgb(22, 120, 60);
                _statusLabel.Text = "Игра готова к обновлению. Русификатор уже установлен в Localization\\Russian.";
                _installButton.Text = "Обновить русификатор";
                _uninstallButton.Enabled = true;
            }
            else
            {
                _statusLabel.ForeColor = Color.FromArgb(22, 120, 60);
                _statusLabel.Text = "Игра найдена и готова к установке русификатора.";
                _installButton.Text = "Установить русификатор";
                _uninstallButton.Enabled = false;
            }
        }

        private void OnBrowseClick(object sender, EventArgs e)
        {
            using (var dialog = new FolderBrowserDialog())
            {
                dialog.Description = "Выберите папку с установленной игрой Esoteric Ebb";
                if (Directory.Exists(_pathBox.Text))
                {
                    dialog.SelectedPath = _pathBox.Text;
                }
                if (dialog.ShowDialog(this) == DialogResult.OK)
                {
                    _pathBox.Text = dialog.SelectedPath;
                }
            }
        }

        private void OnInstallClick(object sender, EventArgs e)
        {
            string gameDir = _pathBox.Text.Trim();
            string locDir = GetLocalizationDir(gameDir);
            string russianDir = Path.Combine(locDir, "Russian");

            try
            {
                Directory.CreateDirectory(russianDir);

                Stream resStream = Assembly.GetExecutingAssembly().GetManifestResourceStream("ru_localization.zip");
                if (resStream == null)
                {
                    MessageBox.Show(this, "Внутренняя ошибка: архив локализации не найден в сборке.", "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
                    return;
                }

                int count = 0;
                using (resStream)
                using (var archive = new ZipArchive(resStream, ZipArchiveMode.Read))
                {
                    foreach (ZipArchiveEntry entry in archive.Entries)
                    {
                        if (string.IsNullOrEmpty(entry.Name))
                        {
                            continue;
                        }
                        string destPath = Path.Combine(russianDir, entry.Name);
                        entry.ExtractToFile(destPath, true);
                        count++;
                    }
                }

                AppendLog("Успешно скопировано файлов: " + count + " -> " + russianDir);
                RefreshStatus();
                MessageBox.Show(
                    this,
                    "Русификатор успешно установлен!\n\n" +
                    "Запустите Esoteric Ebb и выберите язык «Русский» в настройках\n" +
                    "(или переключайте языки в игре клавишами V / B).",
                    "Готово",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Information
                );
            }
            catch (Exception ex)
            {
                AppendLog("Ошибка установки: " + ex.Message);
                MessageBox.Show(this, "Не удалось установить файлы:\n" + ex.Message, "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private void OnUninstallClick(object sender, EventArgs e)
        {
            string gameDir = _pathBox.Text.Trim();
            string russianDir = Path.Combine(GetLocalizationDir(gameDir), "Russian");
            if (!Directory.Exists(russianDir))
            {
                RefreshStatus();
                return;
            }

            if (MessageBox.Show(
                    this,
                    "Удалить папку русского перевода?\n" + russianDir,
                    "Подтверждение удаления",
                    MessageBoxButtons.YesNo,
                    MessageBoxIcon.Question
                ) != DialogResult.Yes)
            {
                return;
            }

            try
            {
                Directory.Delete(russianDir, true);
                AppendLog("Русификатор удалён: " + russianDir);
                RefreshStatus();
                MessageBox.Show(this, "Русификатор удалён. Оригинальные файлы игры не затронуты.", "Удаление завершено", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            catch (Exception ex)
            {
                AppendLog("Ошибка удаления: " + ex.Message);
                MessageBox.Show(this, "Не удалось удалить папку:\n" + ex.Message, "Ошибка", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private static string DetectGameDirectory()
        {
            var steamRoots = new List<string>();
            AddRegistryPath(steamRoots, Registry.CurrentUser, @"Software\Valve\Steam", "SteamPath");
            AddRegistryPath(steamRoots, Registry.CurrentUser, @"Software\Valve\Steam", "SteamExe");
            AddRegistryPath(steamRoots, Registry.LocalMachine, @"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath");
            AddRegistryPath(steamRoots, Registry.LocalMachine, @"SOFTWARE\Valve\Steam", "InstallPath");

            var libraries = new List<string>();
            var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

            foreach (string root in steamRoots)
            {
                string normalized = NormalizeSteamRoot(root);
                if (string.IsNullOrEmpty(normalized))
                {
                    continue;
                }
                if (seen.Add(normalized))
                {
                    libraries.Add(normalized);
                }

                string vdf = Path.Combine(normalized, "steamapps", "libraryfolders.vdf");
                if (File.Exists(vdf))
                {
                    string content = File.ReadAllText(vdf, Encoding.UTF8);
                    foreach (Match m in Regex.Matches(content, "\"path\"\\s+\"([^\"]+)\""))
                    {
                        string lib = m.Groups[1].Value.Replace("\\\\", "\\").Trim();
                        if (!string.IsNullOrEmpty(lib) && seen.Add(lib))
                        {
                            libraries.Add(lib);
                        }
                    }
                }
            }

            string[] fallbacks =
            {
                @"C:\Program Files (x86)\Steam",
                @"C:\Program Files\Steam",
                @"C:\Steam",
                @"C:\HOME",
                @"D:\Steam",
                @"D:\SteamLibrary",
                @"E:\Steam",
                @"E:\SteamLibrary"
            };
            foreach (string fb in fallbacks)
            {
                if (seen.Add(fb))
                {
                    libraries.Add(fb);
                }
            }

            string bestWithoutLoc = string.Empty;
            foreach (string lib in libraries)
            {
                string candidate = Path.Combine(lib, "steamapps", "common", "Esoteric Ebb");
                if (Directory.Exists(Path.Combine(candidate, "Esoteric Ebb_Data")))
                {
                    if (Directory.Exists(Path.Combine(GetLocalizationDir(candidate), "Official")))
                    {
                        return candidate;
                    }
                    if (string.IsNullOrEmpty(bestWithoutLoc))
                    {
                        bestWithoutLoc = candidate;
                    }
                }
            }

            return bestWithoutLoc;
        }

        private static string NormalizeSteamRoot(string raw)
        {
            if (string.IsNullOrEmpty(raw))
            {
                return string.Empty;
            }
            string cleaned = raw.Replace("/", "\\").Trim();
            if (cleaned.EndsWith("steam.exe", StringComparison.OrdinalIgnoreCase))
            {
                cleaned = Path.GetDirectoryName(cleaned) ?? cleaned;
            }
            return cleaned;
        }

        private static void AddRegistryPath(List<string> dest, RegistryKey hive, string subKey, string valueName)
        {
            try
            {
                using (RegistryKey key = hive.OpenSubKey(subKey))
                {
                    object val = key != null ? key.GetValue(valueName) : null;
                    if (val != null)
                    {
                        string s = val.ToString();
                        if (!string.IsNullOrEmpty(s))
                        {
                            dest.Add(s);
                        }
                    }
                }
            }
            catch
            {
            }
        }
    }
}
