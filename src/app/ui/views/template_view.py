from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QPushButton, QDialog, QLineEdit, 
                               QTextEdit, QFileDialog, QMessageBox, QHeaderView,
                               QCheckBox)
from PySide6.QtCore import Qt
from src.app.modules.template_manager import TemplateManager

class TemplateView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.template_manager = None
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(4)
        self.table_widget.setHorizontalHeaderLabels(['模板名称', '文件名称', '描述', '默认'])
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_widget.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table_widget)
        
        button_layout = QHBoxLayout()
        self.add_btn = QPushButton('添加模板')
        self.add_btn.setObjectName('ActionButton')
        self.delete_btn = QPushButton('删除模板')
        self.delete_btn.setObjectName('SecondaryButton')
        self.set_default_btn = QPushButton('设为默认')
        self.set_default_btn.setObjectName('SecondaryButton')
        self.refresh_btn = QPushButton('刷新列表')
        self.refresh_btn.setObjectName('BrowseButton')
        
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.set_default_btn)
        button_layout.addWidget(self.refresh_btn)
        layout.addLayout(button_layout)
        
        self.add_btn.clicked.connect(self._add_template)
        self.delete_btn.clicked.connect(self._delete_template)
        self.set_default_btn.clicked.connect(self._set_default)
        self.refresh_btn.clicked.connect(self._refresh_list)
        
    def set_template_manager(self, manager: TemplateManager):
        self.template_manager = manager
        self._refresh_list()
        
    def _refresh_list(self):
        if not self.template_manager:
            return
            
        self.table_widget.setRowCount(0)
        templates = self.template_manager.get_all_templates()
        
        for template in templates:
            row = self.table_widget.rowCount()
            self.table_widget.insertRow(row)
            
            name_item = QTableWidgetItem(template['name'])
            name_item.setData(Qt.UserRole, template['id'])
            self.table_widget.setItem(row, 0, name_item)
            
            self.table_widget.setItem(row, 1, QTableWidgetItem(template['file_name']))
            self.table_widget.setItem(row, 2, QTableWidgetItem(template['description']))
            
            default_check = QCheckBox()
            default_check.setChecked(template['is_default'])
            default_check.setEnabled(False)
            self.table_widget.setCellWidget(row, 3, default_check)
            
    def _add_template(self):
        dialog = AddTemplateDialog(self)
        if dialog.exec() == QDialog.Accepted:
            name = dialog.name_edit.text().strip()
            file_path = dialog.file_path_edit.text().strip()
            description = dialog.description_edit.toPlainText().strip()
            
            if not name or not file_path:
                QMessageBox.warning(self, '提示', '请填写模板名称和选择文件')
                return
                
            if self.template_manager.add_template(name, file_path, description):
                QMessageBox.information(self, '成功', '模板添加成功')
                self._refresh_list()
            else:
                QMessageBox.warning(self, '失败', '模板添加失败')
                
    def _delete_template(self):
        selected_rows = self.table_widget.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, '提示', '请选择要删除的模板')
            return
            
        row = selected_rows[0].row()
        template_id = self.table_widget.item(row, 0).data(Qt.UserRole)
        
        reply = QMessageBox.question(self, '确认删除', '确定要删除该模板吗？',
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            if self.template_manager.delete_template(template_id):
                QMessageBox.information(self, '成功', '模板删除成功')
                self._refresh_list()
            else:
                QMessageBox.warning(self, '失败', '模板删除失败')
                
    def _set_default(self):
        selected_rows = self.table_widget.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, '提示', '请选择要设为默认的模板')
            return
            
        row = selected_rows[0].row()
        template_id = self.table_widget.item(row, 0).data(Qt.UserRole)
        
        if self.template_manager.set_default(template_id):
            QMessageBox.information(self, '成功', '已设为默认模板')
            self._refresh_list()
        else:
            QMessageBox.warning(self, '失败', '设置默认模板失败')

class AddTemplateDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('添加模板')
        self.resize(400, 250)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLineEdit('模板名称'))
        self.name_edit = QLineEdit()
        name_layout.addWidget(self.name_edit)
        layout.addLayout(name_layout)
        
        file_layout = QHBoxLayout()
        file_layout.addWidget(QLineEdit('模板文件'))
        self.file_path_edit = QLineEdit()
        browse_btn = QPushButton('浏览')
        browse_btn.clicked.connect(self._browse_file)
        file_layout.addWidget(self.file_path_edit)
        file_layout.addWidget(browse_btn)
        layout.addLayout(file_layout)
        
        desc_layout = QHBoxLayout()
        desc_layout.addWidget(QLineEdit('描述'))
        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(60)
        desc_layout.addWidget(self.description_edit)
        layout.addLayout(desc_layout)
        
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton('确定')
        cancel_btn = QPushButton('取消')
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
    def _browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, '选择模板文件', '', 
                                                   'Excel文件 (*.xlsx *.xlsm)')
        if file_path:
            self.file_path_edit.setText(file_path)