import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QPushButton, QDialog, QLineEdit, 
                               QFileDialog, QMessageBox, QHeaderView, QLabel,
                               QComboBox, QSplitter, QFrame, QRadioButton,
                               QSizePolicy)
from PySide6.QtCore import Qt, Slot
from src.app.modules.version_manager import VersionManager
from src.app.modules.template_parser import TemplateParser
from src.app.modules.batch_converter import BatchConverter
from src.app.modules.mapping_table import MappingTable

class MappingView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.version_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'versions')
        self.version_manager = VersionManager(self.version_dir)
        self.parser = TemplateParser()
        self.converter = BatchConverter()
        self.mapping_table = MappingTable()
        
        self.current_version = None
        self.source_fields = []
        self.mapping_table_path = ''
        
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        top_layout = QHBoxLayout()
        
        self.version_combo = QComboBox()
        self.version_combo.currentIndexChanged.connect(self._on_version_changed)
        top_layout.addWidget(QLabel('模板版本:'))
        top_layout.addWidget(self.version_combo)
        
        self.refresh_btn = QPushButton('刷新版本')
        self.refresh_btn.setObjectName('SecondaryButton')
        self.refresh_btn.clicked.connect(self._refresh_versions)
        top_layout.addWidget(self.refresh_btn)
        
        self.create_version_btn = QPushButton('创建版本')
        self.create_version_btn.setObjectName('ActionButton')
        self.create_version_btn.clicked.connect(self._create_version)
        top_layout.addWidget(self.create_version_btn)
        
        layout.addLayout(top_layout)
        
        mapping_source_layout = QHBoxLayout()
        
        self.radio_source = QRadioButton('从数据源字段映射')
        self.radio_source.setChecked(True)
        self.radio_source.toggled.connect(self._on_mapping_type_changed)
        mapping_source_layout.addWidget(self.radio_source)
        
        self.radio_table = QRadioButton('从对应表映射')
        self.radio_table.toggled.connect(self._on_mapping_type_changed)
        mapping_source_layout.addWidget(self.radio_table)
        
        self.mapping_table_edit = QLineEdit()
        self.mapping_table_edit.setPlaceholderText('选择对应表文件...')
        self.mapping_table_edit.setEnabled(False)
        mapping_source_layout.addWidget(self.mapping_table_edit)
        
        self.browse_table_btn = QPushButton('浏览')
        self.browse_table_btn.setObjectName('BrowseButton')
        self.browse_table_btn.clicked.connect(self._browse_mapping_table)
        self.browse_table_btn.setEnabled(False)
        mapping_source_layout.addWidget(self.browse_table_btn)
        
        layout.addLayout(mapping_source_layout)
        
        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.splitter.setMinimumHeight(600)
        
        self.template_frame = QFrame()
        self.template_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        template_layout = QVBoxLayout(self.template_frame)
        
        template_label = QLabel('模板表头结构')
        template_label.setStyleSheet('font-weight: bold;')
        template_layout.addWidget(template_label)
        
        self.template_table = QTableWidget()
        self.template_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.template_table.setColumnCount(4)
        self.template_table.setHorizontalHeaderLabels(['行号', '列号', '字段名称', '数据来源'])
        self.template_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.template_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.template_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.template_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.template_table.verticalHeader().setVisible(False)
        self.template_table.verticalHeader().setDefaultSectionSize(28)
        self.template_table.setMinimumHeight(500)
        self.template_table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.template_table.setStyleSheet("""
            QTableWidget {
                background-color: #1E1E2E;
                border: 1px solid #3F3F5A;
                border-radius: 8px;
                color: #FFFFFF;
                font-size: 13px;
                gridline-color: #3F3F5A;
            }
            QTableWidget::item {
                padding: 6px 10px;
                border-bottom: 1px solid #3F3F5A;
                height: 32px;
                color: #FFFFFF;
                background-color: #1E1E2E;
            }
            QTableWidget::item:hover {
                background-color: #2D2D44;
            }
            QTableWidget::item:selected {
                background-color: #3B82F6;
                color: #FFFFFF;
            }
            QHeaderView {
                background-color: #252536;
                border: none;
                outline: none;
            }
            QHeaderView::section {
                background-color: #252536 !important;
                color: #A1A1AA !important;
                padding: 8px 12px;
                border: none;
                border-bottom: 1px solid #3F3F5A;
                font-size: 12px;
                font-weight: 500;
                outline: none;
            }
            QHeaderView::section:horizontal {
                background-color: #252536 !important;
                color: #A1A1AA !important;
            }
            QHeaderView::section:vertical {
                background-color: #1E1E2E !important;
                color: #FFFFFF !important;
                border-right: 1px solid #3F3F5A;
            }
            QComboBox {
                background-color: #2A2A3E;
                border: 1px solid #3F3F5A;
                border-radius: 4px;
                padding: 2px 8px;
                color: #FFFFFF;
                font-size: 11px;
                min-width: 150px;
                max-width: 250px;
            }
            QComboBox::drop-down {
                background-color: #252536;
                border: none;
                border-left: 1px solid #3F3F5A;
                width: 18px;
            }
            QComboBox::down-arrow {
                image: none;
                border: 2px solid transparent;
                border-top-color: #A1A1AA;
            }
            QComboBox QAbstractItemView {
                background-color: #252536;
                border: 1px solid #3F3F5A;
                color: #FFFFFF;
                selection-background-color: #3B82F6;
                font-size: 11px;
                min-width: 200px;
            }
        """)
        template_layout.addWidget(self.template_table)
        
        self.splitter.addWidget(self.template_frame)
        
        self.source_frame = QFrame()
        source_layout = QVBoxLayout(self.source_frame)
        
        source_label = QLabel('可用数据源字段')
        source_label.setStyleSheet('font-weight: bold;')
        source_layout.addWidget(source_label)
        
        self.source_table = QTableWidget()
        self.source_table.setColumnCount(2)
        self.source_table.setHorizontalHeaderLabels(['字段名称', '示例值'])
        self.source_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.source_table.verticalHeader().setVisible(False)
        self.source_table.setStyleSheet("""
            QTableWidget {
                background-color: #1E1E2E;
                border: 1px solid #3F3F5A;
                border-radius: 8px;
                color: #FFFFFF;
                font-size: 13px;
                gridline-color: #3F3F5A;
            }
            QTableWidget::item {
                padding: 6px 10px;
                border-bottom: 1px solid #3F3F5A;
                height: 28px;
                color: #FFFFFF;
                background-color: #1E1E2E;
            }
            QTableWidget::item:hover {
                background-color: #2D2D44;
            }
            QTableWidget::item:selected {
                background-color: #3B82F6;
                color: #FFFFFF;
            }
            QHeaderView {
                background-color: #252536;
                border: none;
                outline: none;
            }
            QHeaderView::section {
                background-color: #252536 !important;
                color: #A1A1AA !important;
                padding: 8px 12px;
                border: none;
                border-bottom: 1px solid #3F3F5A;
                font-size: 12px;
                font-weight: 500;
                outline: none;
            }
            QHeaderView::section:horizontal {
                background-color: #252536 !important;
                color: #A1A1AA !important;
            }
            QHeaderView::section:vertical {
                background-color: #1E1E2E !important;
                color: #FFFFFF !important;
                border-right: 1px solid #3F3F5A;
            }
        """)
        source_layout.addWidget(self.source_table)
        
        load_source_btn = QPushButton('加载数据源')
        load_source_btn.setObjectName('BrowseButton')
        load_source_btn.clicked.connect(self._load_source_fields)
        source_layout.addWidget(load_source_btn)
        
        self.splitter.addWidget(self.source_frame)
        
        layout.addWidget(self.splitter)
        
        button_layout = QHBoxLayout()
        self.save_btn = QPushButton('保存映射')
        self.save_btn.setObjectName('ActionButton')
        self.activate_btn = QPushButton('设为活跃版本')
        self.activate_btn.setObjectName('SecondaryButton')
        self.batch_convert_btn = QPushButton('批量转换')
        self.batch_convert_btn.setObjectName('ActionButton')
        self.delete_version_btn = QPushButton('删除版本')
        self.delete_version_btn.setObjectName('SecondaryButton')
        
        self.save_btn.clicked.connect(self._save_mapping)
        self.activate_btn.clicked.connect(self._activate_version)
        self.batch_convert_btn.clicked.connect(self._batch_convert)
        self.delete_version_btn.clicked.connect(self._delete_version)
        
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.activate_btn)
        button_layout.addWidget(self.batch_convert_btn)
        button_layout.addWidget(self.delete_version_btn)
        layout.addLayout(button_layout)
        
        self._refresh_versions()
    
    def _refresh_versions(self):
        self.version_combo.clear()
        versions = self.version_manager.get_all_versions()
        
        for version in versions:
            name = version['name']
            if version.get('is_active'):
                name += ' (当前)'
            self.version_combo.addItem(name, version['id'])
        
        if versions:
            self._on_version_changed(0)
    
    def _on_version_changed(self, index):
        if index < 0:
            return
        
        version_id = self.version_combo.itemData(index)
        self.current_version = self.version_manager.get_version_config(version_id)
        
        if self.current_version:
            self._populate_template_table()
    
    def _populate_template_table(self):
        if not self.current_version:
            return
        
        headers = self.current_version.get('headers', [])
        self.template_table.setRowCount(len(headers))
        
        is_table_mode = self.radio_table.isChecked()
        
        for row, header in enumerate(headers):
            self.template_table.setItem(row, 0, QTableWidgetItem(str(header['row'])))
            self.template_table.setItem(row, 1, QTableWidgetItem(header.get('col', 'A')))
            self.template_table.setItem(row, 2, QTableWidgetItem(header['label']))
            
            source_combo = QComboBox()
            
            if is_table_mode:
                source_combo.addItem('保持不变', '')
                source_combo.addItem('自动匹配', 'auto')
                
                if self.mapping_table_path:
                    table_headers = self.mapping_table.get_headers()
                    if table_headers:
                        for h in table_headers:
                            source_combo.addItem(h, h)
                    else:
                        source_combo.addItem('(未加载到表头)', '')
                else:
                    source_combo.addItem('(请先选择对应表)', '')
                
                mapping_type = header.get('mapping_type')
                source_key = header.get('source_key', '')
                if source_key:
                    idx = source_combo.findData(source_key)
                    if idx >= 0:
                        source_combo.setCurrentIndex(idx)
            else:
                source_combo.addItem('保持不变', '')
                
                if self.source_fields:
                    for field in self.source_fields:
                        source_combo.addItem(field['label'], field['key'])
                else:
                    source_combo.addItem('(请先加载数据源)', '')
                
                if header.get('source_key'):
                    idx = source_combo.findData(header['source_key'])
                    if idx >= 0:
                        source_combo.setCurrentIndex(idx)
            
            source_combo.currentIndexChanged.connect(
                lambda idx, row=row: self._on_source_changed(row, idx)
            )
            self.template_table.setCellWidget(row, 3, source_combo)
    
    def _on_source_changed(self, row, idx):
        if not self.current_version:
            return
        
        is_table_mode = self.radio_table.isChecked()
        source_combo = self.template_table.cellWidget(row, 3)
        source_key = source_combo.itemData(idx)
        
        if source_key and source_key != 'auto':
            self.current_version['headers'][row]['source_key'] = source_key
            self.current_version['headers'][row]['mapped'] = True
            self.current_version['headers'][row]['mapping_type'] = 'table' if is_table_mode else 'source'
        elif source_key == 'auto':
            self.current_version['headers'][row]['source_key'] = source_key
            self.current_version['headers'][row]['mapped'] = True
            self.current_version['headers'][row]['mapping_type'] = 'table'
        else:
            self.current_version['headers'][row]['source_key'] = ''
            self.current_version['headers'][row]['mapped'] = False
            self.current_version['headers'][row]['mapping_type'] = ''
    
    def _on_mapping_type_changed(self):
        """切换映射类型"""
        if self.radio_table.isChecked():
            self.mapping_table_edit.setEnabled(True)
            self.browse_table_btn.setEnabled(True)
            self.source_frame.setEnabled(False)
        else:
            self.mapping_table_edit.setEnabled(False)
            self.browse_table_btn.setEnabled(False)
            self.source_frame.setEnabled(True)
        
        self._populate_template_table()
    
    def _browse_mapping_table(self):
        """浏览对应表文件"""
        file_path, _ = QFileDialog.getOpenFileName(self, '选择对应表文件', '', 
                                                   'Excel文件 (*.xlsx *.xlsm)')
        if file_path:
            self.mapping_table_path = file_path
            self.mapping_table_edit.setText(file_path)
            self.mapping_table.load_table(file_path)
            self._populate_template_table()
    
    def _load_source_fields(self):
        file_path, _ = QFileDialog.getOpenFileName(self, '选择数据源文件', '', 'Excel文件 (*.xlsx)')
        if file_path:
            self.source_fields = self.parser.extract_data_fields(file_path)
            self._populate_source_table()
            self._populate_template_table()
    
    def _populate_source_table(self):
        self.source_table.setRowCount(0)
        
        for field in self.source_fields:
            row = self.source_table.rowCount()
            self.source_table.insertRow(row)
            self.source_table.setItem(row, 0, QTableWidgetItem(field['label']))
            self.source_table.setItem(row, 1, QTableWidgetItem(field['sample_value']))
    
    def _create_version(self):
        dialog = CreateVersionDialog(self)
        if dialog.exec() == QDialog.Accepted:
            template_path = dialog.template_edit.text().strip()
            version_name = dialog.name_edit.text().strip()
            description = dialog.desc_edit.text().strip()
            
            if not template_path:
                QMessageBox.warning(self, '提示', '请选择模板文件')
                return
            
            if not version_name:
                QMessageBox.warning(self, '提示', '请输入版本名称')
                return
            
            if self.version_manager.create_version(template_path, version_name, description):
                QMessageBox.information(self, '成功', '版本创建成功')
                self._refresh_versions()
            else:
                QMessageBox.warning(self, '失败', '版本创建失败')
    
    def _save_mapping(self):
        if not self.current_version:
            QMessageBox.warning(self, '提示', '请先选择一个版本')
            return
        
        version_id = self.current_version['id']
        
        if self.version_manager.update_version_mapping(version_id, self.current_version['headers']):
            QMessageBox.information(self, '成功', '映射配置已保存')
        else:
            QMessageBox.warning(self, '失败', '保存失败')
    
    def _activate_version(self):
        if not self.current_version:
            QMessageBox.warning(self, '提示', '请先选择一个版本')
            return
        
        version_id = self.current_version['id']
        
        if self.version_manager.activate_version(version_id):
            QMessageBox.information(self, '成功', '版本已激活')
            self._refresh_versions()
        else:
            QMessageBox.warning(self, '失败', '激活失败')
    
    def _batch_convert(self):
        if not self.current_version:
            QMessageBox.warning(self, '提示', '请先选择一个版本')
            return
        
        if self.radio_table.isChecked() and not self.mapping_table_path:
            QMessageBox.warning(self, '提示', '请先选择对应表文件')
            return
        
        input_dir = QFileDialog.getExistingDirectory(self, '选择输入目录')
        if not input_dir:
            return
        
        output_dir = QFileDialog.getExistingDirectory(self, '选择输出目录')
        if not output_dir:
            return
        
        excel_files = [f for f in os.listdir(input_dir) if f.endswith('.xlsx')]
        
        if not excel_files:
            QMessageBox.warning(self, '提示', '输入目录中没有Excel文件')
            return
        
        reply = QMessageBox.question(self, '确认转换', 
                                     f'将转换 {len(excel_files)} 个文件，确定继续吗？',
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            mapping_table_path = self.mapping_table_path if self.radio_table.isChecked() else None
            success, failed, errors = self.converter.migrate_format(
                input_dir, self.current_version, output_dir, mapping_table_path
            )
            
            msg = f'转换完成！\n成功: {success} 个\n失败: {failed} 个'
            if errors:
                msg += '\n\n失败详情:'
                for file_path, error in errors[:5]:
                    msg += f'\n{os.path.basename(file_path)}: {error}'
                if len(errors) > 5:
                    msg += f'\n... 还有 {len(errors) - 5} 个失败'
            
            QMessageBox.information(self, '完成', msg)
    
    def _delete_version(self):
        if not self.current_version:
            QMessageBox.warning(self, '提示', '请先选择一个版本')
            return
        
        reply = QMessageBox.question(self, '确认删除', 
                                     '确定要删除这个版本吗？此操作不可恢复。',
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            version_id = self.current_version['id']
            if self.version_manager.delete_version(version_id):
                QMessageBox.information(self, '成功', '版本已删除')
                self._refresh_versions()
            else:
                QMessageBox.warning(self, '失败', '删除失败')

class CreateVersionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('创建模板版本')
        self.resize(450, 220)
        self.setStyleSheet("""
            QDialog {
                background-color: #252536;
            }
            QLabel {
                color: #FFFFFF;
                font-size: 14px;
            }
            QLineEdit {
                background-color: #2A2A3E;
                border: 1px solid #3F3F5A;
                border-radius: 8px;
                padding: 8px 12px;
                color: #FFFFFF;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #3B82F6;
                outline: none;
            }
            QPushButton#ActionButton {
                background-color: #3B82F6;
                color: #FFFFFF;
                border: none;
                padding: 10px 24px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton#ActionButton:hover {
                background-color: #2563EB;
            }
            QPushButton#SecondaryButton {
                background-color: #2D2D44;
                color: #FFFFFF;
                border: 1px solid #3F3F5A;
                padding: 10px 24px;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton#SecondaryButton:hover {
                background-color: #3F3F5A;
            }
            QPushButton#BrowseButton {
                background-color: #2D2D44;
                color: #FFFFFF;
                border: 1px solid #3F3F5A;
                padding: 8px 16px;
                border-radius: 8px;
                font-size: 13px;
            }
            QPushButton#BrowseButton:hover {
                background-color: #3F3F5A;
            }
        """)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        template_layout = QHBoxLayout()
        template_layout.addWidget(QLabel('模板文件:'))
        self.template_edit = QLineEdit()
        browse_btn = QPushButton('浏览')
        browse_btn.setObjectName('BrowseButton')
        browse_btn.clicked.connect(self._browse_template)
        template_layout.addWidget(self.template_edit)
        template_layout.addWidget(browse_btn)
        layout.addLayout(template_layout)
        
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel('版本名称:'))
        self.name_edit = QLineEdit()
        name_layout.addWidget(self.name_edit)
        layout.addLayout(name_layout)
        
        desc_layout = QHBoxLayout()
        desc_layout.addWidget(QLabel('描述:'))
        self.desc_edit = QLineEdit()
        desc_layout.addWidget(self.desc_edit)
        layout.addLayout(desc_layout)
        
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton('确定')
        ok_btn.setObjectName('ActionButton')
        ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton('取消')
        cancel_btn.setObjectName('SecondaryButton')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
    def _browse_template(self):
        file_path, _ = QFileDialog.getOpenFileName(self, '选择模板文件', '', 
                                                   'Excel文件 (*.xlsx *.xlsm)')
        if file_path:
            self.template_edit.setText(file_path)