from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QPushButton, QLineEdit, 
                               QFileDialog, QMessageBox, QHeaderView, QLabel,
                               QSpinBox, QComboBox, QTextEdit)
from PySide6.QtCore import Qt
from src.app.modules.batch_rename import BatchRename

class RenameView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.rename_tool = BatchRename()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        top_layout = QHBoxLayout()
        
        select_btn = QPushButton('选择文件')
        select_btn.setObjectName('BrowseButton')
        select_btn.clicked.connect(self._select_files)
        top_layout.addWidget(select_btn)
        
        layout.addLayout(top_layout)
        
        rule_layout = QVBoxLayout()
        
        pattern_layout = QHBoxLayout()
        pattern_layout.addWidget(QLabel('命名规则:'))
        self.pattern_edit = QLineEdit('{prefix}_{name}_{num}')
        pattern_layout.addWidget(self.pattern_edit)
        
        apply_btn = QPushButton('应用规则')
        apply_btn.setObjectName('SecondaryButton')
        apply_btn.clicked.connect(self._apply_pattern)
        pattern_layout.addWidget(apply_btn)
        rule_layout.addLayout(pattern_layout)
        
        params_layout = QHBoxLayout()
        
        prefix_layout = QHBoxLayout()
        prefix_layout.addWidget(QLabel('前缀:'))
        self.prefix_edit = QLineEdit()
        prefix_layout.addWidget(self.prefix_edit)
        params_layout.addLayout(prefix_layout)
        
        suffix_layout = QHBoxLayout()
        suffix_layout.addWidget(QLabel('后缀:'))
        self.suffix_edit = QLineEdit()
        suffix_layout.addWidget(self.suffix_edit)
        params_layout.addLayout(suffix_layout)
        
        start_num_layout = QHBoxLayout()
        start_num_layout.addWidget(QLabel('起始序号:'))
        self.start_num_spin = QSpinBox()
        self.start_num_spin.setMinimum(1)
        self.start_num_spin.setValue(1)
        start_num_layout.addWidget(self.start_num_spin)
        params_layout.addLayout(start_num_layout)
        
        padding_layout = QHBoxLayout()
        padding_layout.addWidget(QLabel('序号位数:'))
        self.padding_spin = QSpinBox()
        self.padding_spin.setRange(1, 6)
        self.padding_spin.setValue(3)
        padding_layout.addWidget(self.padding_spin)
        params_layout.addLayout(padding_layout)
        
        rule_layout.addLayout(params_layout)
        
        layout.addLayout(rule_layout)
        
        tips_label = QLabel('可用变量: {name}原始名 {num}序号 {date}日期 {time}时间 {prefix}前缀 {suffix}后缀')
        tips_label.setStyleSheet('color: #888; font-size: 12px;')
        layout.addWidget(tips_label)
        
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(2)
        self.table_widget.setHorizontalHeaderLabels(['原文件名', '新文件名'])
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table_widget)
        
        button_layout = QHBoxLayout()
        self.execute_btn = QPushButton('执行重命名')
        self.execute_btn.setObjectName('ActionButton')
        self.clear_btn = QPushButton('清空列表')
        self.clear_btn.setObjectName('SecondaryButton')
        
        button_layout.addWidget(self.execute_btn)
        button_layout.addWidget(self.clear_btn)
        layout.addLayout(button_layout)
        
        self.execute_btn.clicked.connect(self._execute_rename)
        self.clear_btn.clicked.connect(self._clear_list)
        
    def _select_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, '选择要重命名的文件', '', '所有文件 (*.*)')
        if files:
            self.rename_tool.set_files(files)
            self._update_table()
            
    def _update_table(self):
        self.table_widget.setRowCount(0)
        for old_path, new_path in self.rename_tool.rename_mapping:
            row = self.table_widget.rowCount()
            self.table_widget.insertRow(row)
            self.table_widget.setItem(row, 0, QTableWidgetItem(os.path.basename(old_path)))
            self.table_widget.setItem(row, 1, QTableWidgetItem(os.path.basename(new_path)))
            
    def _apply_pattern(self):
        if not self.rename_tool.file_list:
            QMessageBox.warning(self, '提示', '请先选择文件')
            return
            
        pattern = self.pattern_edit.text().strip()
        if not pattern:
            QMessageBox.warning(self, '提示', '请输入命名规则')
            return
            
        prefix = self.prefix_edit.text().strip()
        suffix = self.suffix_edit.text().strip()
        start_num = self.start_num_spin.value()
        padding = self.padding_spin.value()
        
        self.rename_tool.generate_new_names(pattern, prefix, suffix, start_num, padding)
        self._update_table()
        
    def _execute_rename(self):
        if not self.rename_tool.rename_mapping:
            QMessageBox.warning(self, '提示', '请先选择文件并应用命名规则')
            return
            
        reply = QMessageBox.question(self, '确认重命名', 
                                     f'确定要重命名 {len(self.rename_tool.rename_mapping)} 个文件吗？',
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            success, failed, errors = self.rename_tool.execute_rename()
            msg = f'成功: {success} 个文件\n失败: {failed} 个文件'
            if errors:
                msg += '\n\n失败详情:'
                for old_path, error in errors:
                    msg += f'\n{os.path.basename(old_path)}: {error}'
            QMessageBox.information(self, '完成', msg)
            self._clear_list()
            
    def _clear_list(self):
        self.rename_tool.set_files([])
        self.table_widget.setRowCount(0)