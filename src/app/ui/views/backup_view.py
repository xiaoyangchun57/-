from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QPushButton, QDialog, QLineEdit, 
                               QFileDialog, QMessageBox, QHeaderView, QLabel)
from PySide6.QtCore import Qt
from src.app.modules.backup_manager import BackupManager

class BackupView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.backup_manager = None
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(5)
        self.table_widget.setHorizontalHeaderLabels(['备份名称', '文件数', '大小', '源路径', '创建时间'])
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_widget.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table_widget)
        
        button_layout = QHBoxLayout()
        self.create_btn = QPushButton('创建备份')
        self.create_btn.setObjectName('ActionButton')
        self.restore_btn = QPushButton('恢复备份')
        self.restore_btn.setObjectName('ActionButton')
        self.delete_btn = QPushButton('删除备份')
        self.delete_btn.setObjectName('SecondaryButton')
        self.cleanup_btn = QPushButton('清理旧备份')
        self.cleanup_btn.setObjectName('SecondaryButton')
        self.refresh_btn = QPushButton('刷新列表')
        self.refresh_btn.setObjectName('BrowseButton')
        
        button_layout.addWidget(self.create_btn)
        button_layout.addWidget(self.restore_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.cleanup_btn)
        button_layout.addWidget(self.refresh_btn)
        layout.addLayout(button_layout)
        
        self.create_btn.clicked.connect(self._create_backup)
        self.restore_btn.clicked.connect(self._restore_backup)
        self.delete_btn.clicked.connect(self._delete_backup)
        self.cleanup_btn.clicked.connect(self._cleanup_backups)
        self.refresh_btn.clicked.connect(self._refresh_list)
        
    def set_backup_manager(self, manager: BackupManager):
        self.backup_manager = manager
        self._refresh_list()
        
    def _refresh_list(self):
        if not self.backup_manager:
            return
            
        self.table_widget.setRowCount(0)
        backups = self.backup_manager.get_all_backups()
        
        for backup in backups:
            row = self.table_widget.rowCount()
            self.table_widget.insertRow(row)
            
            name_item = QTableWidgetItem(backup['name'])
            name_item.setData(Qt.UserRole, backup['id'])
            self.table_widget.setItem(row, 0, name_item)
            
            self.table_widget.setItem(row, 1, QTableWidgetItem(str(backup['file_count'])))
            self.table_widget.setItem(row, 2, QTableWidgetItem(self._format_size(backup['size'])))
            self.table_widget.setItem(row, 3, QTableWidgetItem(backup['source_path']))
            
            created_at = backup['created_at'].replace('T', ' ')[:19]
            self.table_widget.setItem(row, 4, QTableWidgetItem(created_at))
            
    def _format_size(self, size: int) -> str:
        if size < 1024:
            return f"{size} B"
        elif size < 1024 * 1024:
            return f"{size / 1024:.2f} KB"
        else:
            return f"{size / (1024 * 1024):.2f} MB"
            
    def _create_backup(self):
        dialog = CreateBackupDialog(self)
        if dialog.exec() == QDialog.Accepted:
            source_path = dialog.source_edit.text().strip()
            backup_name = dialog.name_edit.text().strip()
            
            if not source_path:
                QMessageBox.warning(self, '提示', '请选择要备份的文件或文件夹')
                return
                
            if self.backup_manager.create_backup(source_path, backup_name):
                QMessageBox.information(self, '成功', '备份创建成功')
                self._refresh_list()
            else:
                QMessageBox.warning(self, '失败', '备份创建失败')
                
    def _restore_backup(self):
        selected_rows = self.table_widget.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, '提示', '请选择要恢复的备份')
            return
            
        row = selected_rows[0].row()
        backup_id = self.table_widget.item(row, 0).data(Qt.UserRole)
        
        dest_path = QFileDialog.getExistingDirectory(self, '选择恢复目录')
        if not dest_path:
            return
            
        reply = QMessageBox.question(self, '确认恢复', 
                                     f'确定要将备份恢复到 {dest_path} 吗？',
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            if self.backup_manager.restore_backup(backup_id, dest_path):
                QMessageBox.information(self, '成功', '备份恢复成功')
            else:
                QMessageBox.warning(self, '失败', '备份恢复失败')
                
    def _delete_backup(self):
        selected_rows = self.table_widget.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, '提示', '请选择要删除的备份')
            return
            
        row = selected_rows[0].row()
        backup_id = self.table_widget.item(row, 0).data(Qt.UserRole)
        
        reply = QMessageBox.question(self, '确认删除', '确定要删除该备份吗？',
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            if self.backup_manager.delete_backup(backup_id):
                QMessageBox.information(self, '成功', '备份删除成功')
                self._refresh_list()
            else:
                QMessageBox.warning(self, '失败', '备份删除失败')
                
    def _cleanup_backups(self):
        reply = QMessageBox.question(self, '确认清理', 
                                     '将删除7天前的备份，确定继续吗？',
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            deleted_count = self.backup_manager.cleanup_old_backups()
            QMessageBox.information(self, '完成', f'已清理 {deleted_count} 个旧备份')
            self._refresh_list()

class CreateBackupDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('创建备份')
        self.resize(500, 150)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        source_layout = QHBoxLayout()
        source_layout.addWidget(QLabel('备份源:'))
        self.source_edit = QLineEdit()
        browse_btn = QPushButton('浏览')
        browse_btn.clicked.connect(self._browse_source)
        source_layout.addWidget(self.source_edit)
        source_layout.addWidget(browse_btn)
        layout.addLayout(source_layout)
        
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel('备份名称:'))
        self.name_edit = QLineEdit()
        name_layout.addWidget(self.name_edit)
        layout.addLayout(name_layout)
        
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton('确定')
        cancel_btn = QPushButton('取消')
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
    def _browse_source(self):
        dir_path = QFileDialog.getExistingDirectory(self, '选择要备份的文件夹')
        if dir_path:
            self.source_edit.setText(dir_path)