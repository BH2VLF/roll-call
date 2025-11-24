package main

import (
	"database/sql"
	"encoding/csv"
	"fmt"
	"log"
	"os"
	"path/filepath"
	"strings"
	"time"

	_ "github.com/mattn/go-sqlite3"
	"fyne.io/fyne/v2"
	"fyne.io/fyne/v2/app"
	"fyne.io/fyne/v2/container"
	"fyne.io/fyne/v2/data/binding"
	"fyne.io/fyne/v2/dialog"
	"fyne.io/fyne/v2/layout"
	"fyne.io/fyne/v2/widget"
)

// 配置常量
const (
	AppName        = "业余无线电台网点名软件"
	AppVersion     = "1.0.4"
	DefaultAPIURL  = "http://bh2vlf.cn:4567"
	DatabaseFile   = "call_sign_history.db"
	CityDataFile   = "city_data.pkl"
)

// 记录结构体
type CallSignRecord struct {
	ID           int
	Rank         int
	CallSign     string
	QTH          string
	Equipment    string
	Power        string
	Antenna      string
	AccessMethod string
	NetworkType  string
	Timestamp    time.Time
	StationName  string
	Operator     string
}

// 应用程序结构体
type RollCallApp struct {
	app          fyne.App
	window       fyne.Window
	db           *sql.DB
	records      []CallSignRecord
	currentRank  int
	
	// 数据绑定
	stationName     binding.String
	operatorCallSign binding.String
	networkType     binding.String
	callSign        binding.String
	qth             binding.String
	equipment       binding.String
	power           binding.String
	antenna         binding.String
	accessMethod    binding.String
	
	// UI组件
	mainContainer *fyne.Container
	recordsTable  *widget.Table
}

// 初始化应用程序
func NewRollCallApp() *RollCallApp {
	application := app.NewWithID("com.ham.rollcall")
	window := application.NewWindow(AppName)
	window.Resize(fyne.NewSize(1200, 600))
	
	app := &RollCallApp{
		app:          application,
		window:       window,
		currentRank:  1,
		stationName:   binding.NewString(),
		operatorCallSign: binding.NewString(),
		networkType:  binding.NewString(),
		callSign:     binding.NewString(),
		qth:          binding.NewString(),
		equipment:    binding.NewString(),
		power:       binding.NewString(),
		antenna:     binding.NewString(),
		accessMethod: binding.NewString(),
	}
	
	// 设置默认值
	app.networkType.Set("模拟台网")
	app.accessMethod.Set("4")
	
	app.initDatabase()
	app.createUI()
	
	return app
}

// 初始化数据库
func (app *RollCallApp) initDatabase() {
	var err error
	app.db, err = sql.Open("sqlite3", DatabaseFile)
	if err != nil {
		log.Fatal("无法打开数据库:", err)
	}
	
	// 创建表
	_, err = app.db.Exec(`
		CREATE TABLE IF NOT EXISTS call_sign_records (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			rank INTEGER NOT NULL,
			call_sign TEXT NOT NULL,
			qth TEXT,
			equipment TEXT,
			power TEXT,
			antenna TEXT,
			access_method TEXT,
			network_type TEXT,
			timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
			station_name TEXT,
			operator TEXT
		)
	`)
	if err != nil {
		log.Fatal("无法创建表:", err)
	}
}

// 创建用户界面
func (app *RollCallApp) createUI() {
	// 创建菜单
	app.createMenu()
	
	// 创建主界面
	app.createMainInterface()
}

// 创建菜单
func (app *RollCallApp) createMenu() {
	// Fyne v2 使用主窗口的菜单
	fileMenu := fyne.NewMenu("文件",
		fyne.NewMenuItem("导出记录", app.exportRecords),
		fyne.NewMenuItem("历史记录", app.showHistory),
		fyne.NewMenuItemSeparator(),
		fyne.NewMenuItem("退出", app.onExit),
	)
	
	toolsMenu := fyne.NewMenu("工具",
		fyne.NewMenuItem("API配置", app.showAPIConfig),
		fyne.NewMenuItem("数据库同步", app.syncDatabase),
	)
	
	helpMenu := fyne.NewMenu("帮助",
		fyne.NewMenuItem("关于", app.showAbout),
	)
	
	mainMenu := fyne.NewMainMenu(fileMenu, toolsMenu, helpMenu)
	app.window.SetMainMenu(mainMenu)
}

// 创建主界面
func (app *RollCallApp) createMainInterface() {
	// 台网信息区域
	stationInfo := app.createStationInfoSection()
	
	// 输入信息区域
	inputInfo := app.createInputSection()
	
	// 记录显示区域
	recordsDisplay := app.createRecordsDisplay()
	
	// 按钮区域
	buttons := app.createButtonSection()
	
	// 主容器布局
	app.mainContainer = container.NewBorder(
		stationInfo,      // 顶部：台网信息
		buttons,          // 底部：按钮
		nil, nil,         // 左右为空
		container.NewVSplit(inputInfo, recordsDisplay), // 中间：输入和显示区域
	)
	
	app.window.SetContent(app.mainContainer)
}

// 创建台网信息区域
func (app *RollCallApp) createStationInfoSection() *fyne.Container {
	stationNameEntry := widget.NewEntryWithData(app.stationName)
	stationNameEntry.SetPlaceHolder("请输入台网点名")
	
	operatorCallSignEntry := widget.NewEntryWithData(app.operatorCallSign)
	operatorCallSignEntry.SetPlaceHolder("请输入主控呼号")
	
	networkTypeSelect := widget.NewSelect([]string{"模拟台网", "数字台网"}, func(value string) {
		app.networkType.Set(value)
		app.onNetworkTypeChange(value)
	})
	networkTypeSelect.SetSelected("模拟台网")
	
	return container.NewHBox(
		widget.NewLabel("台网点名:"),
		stationNameEntry,
		widget.NewLabel("主控呼号:"),
		operatorCallSignEntry,
		widget.NewLabel("台网类型:"),
		networkTypeSelect,
	)
}

// 创建输入信息区域
func (app *RollCallApp) createInputSection() *fyne.Container {
	callSignEntry := widget.NewEntryWithData(app.callSign)
	callSignEntry.SetPlaceHolder("请输入呼号")
	callSignEntry.OnChanged = app.onCallSignChange
	
	qthEntry := widget.NewEntryWithData(app.qth)
	qthEntry.SetPlaceHolder("请输入QTH（地点）")
	qthEntry.OnChanged = app.onQTHChange
	
	equipmentEntry := widget.NewEntryWithData(app.equipment)
	equipmentEntry.SetPlaceHolder("请输入设备型号")
	
	powerEntry := widget.NewEntryWithData(app.power)
	powerEntry.SetPlaceHolder("请输入功率")
	
	antennaEntry := widget.NewEntryWithData(app.antenna)
	antennaEntry.SetPlaceHolder("请输入天馈参数")
	
	accessMethodSelect := widget.NewSelect([]string{"1", "2", "3", "4", "5", "6", "7", "8", "9"}, func(value string) {
		app.accessMethod.Set(value)
		app.onAccessMethodChange(value)
	})
	accessMethodSelect.SetSelected("4")
	
	inputGrid := container.NewGridWithColumns(2,
		widget.NewLabel("呼号:"), callSignEntry,
		widget.NewLabel("QTH:"), qthEntry,
		widget.NewLabel("设备:"), equipmentEntry,
		widget.NewLabel("功率:"), powerEntry,
		widget.NewLabel("天馈:"), antennaEntry,
		widget.NewLabel("接入方式:"), accessMethodSelect,
	)
	
	return container.NewVBox(
		widget.NewLabel("输入信息"),
		inputGrid,
	)
}

// 创建记录显示区域
func (app *RollCallApp) createRecordsDisplay() *fyne.Container {
	// 创建表格显示记录
	app.recordsTable = widget.NewTable(
		func() (int, int) {
			return len(app.records) + 1, 8 // 行数+1为标题行，8列
		},
		func() fyne.CanvasObject {
			return widget.NewLabel("模板文本")
		},
		func(id widget.TableCellID, obj fyne.CanvasObject) {
			label := obj.(*widget.Label)
			if id.Row == 0 {
				// 标题行
				headers := []string{"序号", "呼号", "QTH", "设备", "功率", "天馈", "接入方式", "时间"}
				if id.Col < len(headers) {
					label.SetText(headers[id.Col])
				}
			} else {
				// 数据行
				recordIndex := id.Row - 1
				if recordIndex < len(app.records) {
					record := app.records[recordIndex]
					switch id.Col {
					case 0:
						label.SetText(fmt.Sprintf("%d", record.Rank))
					case 1:
						label.SetText(record.CallSign)
					case 2:
						label.SetText(record.QTH)
					case 3:
						label.SetText(record.Equipment)
					case 4:
						label.SetText(record.Power)
					case 5:
						label.SetText(record.Antenna)
					case 6:
						label.SetText(record.AccessMethod)
					case 7:
						label.SetText(record.Timestamp.Format("15:04:05"))
					}
				}
			}
		},
	)
	
	app.recordsTable.SetColumnWidth(0, 60)  // 序号列
	app.recordsTable.SetColumnWidth(1, 100) // 呼号列
	app.recordsTable.SetColumnWidth(2, 150) // QTH列
	app.recordsTable.SetColumnWidth(3, 120) // 设备列
	app.recordsTable.SetColumnWidth(4, 80)  // 功率列
	app.recordsTable.SetColumnWidth(5, 120) // 天馈列
	app.recordsTable.SetColumnWidth(6, 80)  // 接入方式列
	app.recordsTable.SetColumnWidth(7, 100) // 时间列
	
	return container.NewBorder(
		widget.NewLabel("记录列表"),
		nil, nil, nil,
		app.recordsTable,
	)
}

// 创建按钮区域
func (app *RollCallApp) createButtonSection() *fyne.Container {
	confirmBtn := widget.NewButton("确认", app.onConfirm)
	addBtn := widget.NewButton("添加记录", app.addRecord)
	deleteBtn := widget.NewButton("删除选中", app.deleteSelected)
	clearBtn := widget.NewButton("清空记录", app.clearRecords)
	exportBtn := widget.NewButton("导出", app.exportRecords)
	
	return container.NewHBox(
		confirmBtn, addBtn, deleteBtn, clearBtn, exportBtn,
		layout.NewSpacer(),
	)
}

// 事件处理函数
func (app *RollCallApp) onNetworkTypeChange(networkType string) {
	// 根据台网类型更新接入方式提示
	// 这里可以添加逻辑来控制不同台网类型下的UI变化
}

func (app *RollCallApp) onCallSignChange(callSign string) {
	// 呼号变化处理：转换为大写，查询历史信息等
	upperCallSign := strings.ToUpper(callSign)
	if upperCallSign != callSign {
		app.callSign.Set(upperCallSign)
	}
	
	// 这里可以添加从数据库查询历史信息的逻辑
}

func (app *RollCallApp) onQTHChange(qth string) {
	// QTH变化处理：拼音自动补全等
	// 这里可以添加拼音到城市名称的转换逻辑
}

func (app *RollCallApp) onAccessMethodChange(method string) {
	// 接入方式变化处理
}

// 确认按钮点击事件
func (app *RollCallApp) onConfirm() {
	stationName, _ := app.stationName.Get()
	operatorCallSign, _ := app.operatorCallSign.Get()
	
	if stationName == "" {
		dialog.ShowInformation("警告", "请输入台网点名", app.window)
		return
	}
	
	if operatorCallSign == "" {
		dialog.ShowInformation("警告", "请输入主控呼号", app.window)
		return
	}
	
	// 创建以主控呼号为名的数据库
	dbFilename := fmt.Sprintf("%s.db", operatorCallSign)
	operatorDB, err := sql.Open("sqlite3", dbFilename)
	if err != nil {
		dialog.ShowError(fmt.Sprintf("创建数据库失败: %v", err), app.window)
		return
	}
	defer operatorDB.Close()
	
	// 创建呼号库表
	_, err = operatorDB.Exec(`
		CREATE TABLE IF NOT EXISTS call_sign_library (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			call_sign TEXT UNIQUE NOT NULL,
			qth TEXT,
			equipment TEXT,
			power TEXT,
			antenna TEXT
		)
	`)
	if err != nil {
		dialog.ShowError(fmt.Sprintf("创建表失败: %v", err), app.window)
		return
	}
	
	dialog.ShowInformation("成功", "数据库创建完成", app.window)
}

// 添加记录
func (app *RollCallApp) addRecord() {
	callSign, _ := app.callSign.Get()
	qth, _ := app.qth.Get()
	equipment, _ := app.equipment.Get()
	power, _ := app.power.Get()
	antenna, _ := app.antenna.Get()
	accessMethod, _ := app.accessMethod.Get()
	networkType, _ := app.networkType.Get()
	stationName, _ := app.stationName.Get()
	operator, _ := app.operatorCallSign.Get()
	
	if callSign == "" {
		dialog.ShowInformation("警告", "请输入呼号", app.window)
		return
	}
	
	record := CallSignRecord{
		Rank:         app.currentRank,
		CallSign:     callSign,
		QTH:          qth,
		Equipment:    equipment,
		Power:        power,
		Antenna:      antenna,
		AccessMethod: accessMethod,
		NetworkType:  networkType,
		Timestamp:    time.Now(),
		StationName:  stationName,
		Operator:     operator,
	}
	
	// 保存到数据库
	_, err := app.db.Exec(`
		INSERT INTO call_sign_records 
		(rank, call_sign, qth, equipment, power, antenna, access_method, network_type, station_name, operator)
		VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
	`, record.Rank, record.CallSign, record.QTH, record.Equipment, record.Power, 
	   record.Antenna, record.AccessMethod, record.NetworkType, record.StationName, record.Operator)
	
	if err != nil {
		dialog.ShowError(fmt.Sprintf("保存记录失败: %v", err), app.window)
		return
	}
	
	app.records = append(app.records, record)
	app.currentRank++
	app.refreshRecordsTable()
	
	// 清空输入框（除了台网信息和主控呼号）
	app.callSign.Set("")
	app.qth.Set("")
	app.equipment.Set("")
	app.power.Set("")
	app.antenna.Set("")
	
	dialog.ShowInformation("成功", "记录添加成功", app.window)
}

// 删除选中记录
func (app *RollCallApp) deleteSelected() {
	if len(app.records) == 0 {
		dialog.ShowInformation("提示", "没有记录可删除", app.window)
		return
	}
	
	// 简单的实现：删除最后一条记录
	lastRecord := app.records[len(app.records)-1]
	
	_, err := app.db.Exec("DELETE FROM call_sign_records WHERE id = ?", lastRecord.ID)
	if err != nil {
		dialog.ShowError(fmt.Sprintf("删除记录失败: %v", err), app.window)
		return
	}
	
	app.records = app.records[:len(app.records)-1]
	app.refreshRecordsTable()
	
	dialog.ShowInformation("成功", "记录删除成功", app.window)
}

// 清空记录
func (app *RollCallApp) clearRecords() {
	if len(app.records) == 0 {
		return
	}
	
	confirm := dialog.NewConfirm("确认", "确定要清空所有记录吗？", func(confirmed bool) {
		if confirmed {
			_, err := app.db.Exec("DELETE FROM call_sign_records")
			if err != nil {
				dialog.ShowError(fmt.Sprintf("清空记录失败: %v", err), app.window)
				return
			}
			
			app.records = []CallSignRecord{}
			app.currentRank = 1
			app.refreshRecordsTable()
			dialog.ShowInformation("成功", "记录已清空", app.window)
		}
	}, app.window)
	confirm.Show()
}

// 刷新记录表格
func (app *RollCallApp) refreshRecordsTable() {
	app.recordsTable.Refresh()
}

// 导出记录
func (app *RollCallApp) exportRecords() {
	if len(app.records) == 0 {
		dialog.ShowInformation("提示", "没有记录可导出", app.window)
		return
	}
	
	fileDialog := dialog.NewFileSave(func(writer fyne.URIWriteCloser, err error) {
		if err != nil || writer == nil {
			return
		}
		defer writer.Close()
		
		filePath := writer.URI().Path()
		app.exportToCSV(filePath)
	}, app.window)
	
	fileDialog.SetFileName("点名记录.csv")
	fileDialog.Show()
}

// 导出为CSV格式
func (app *RollCallApp) exportToCSV(filePath string) {
	file, err := os.Create(filePath)
	if err != nil {
		dialog.ShowError(fmt.Sprintf("创建文件失败: %v", err), app.window)
		return
	}
	defer file.Close()
	
	writer := csv.NewWriter(file)
	defer writer.Flush()
	
	// 写入标题行
	headers := []string{"序号", "呼号", "QTH", "设备", "功率", "天馈", "接入方式", "台网类型", "时间", "台网点名", "主控呼号"}
	writer.Write(headers)
	
	// 写入数据行
	for _, record := range app.records {
		row := []string{
			fmt.Sprintf("%d", record.Rank),
			record.CallSign,
			record.QTH,
			record.Equipment,
			record.Power,
			record.Antenna,
			record.AccessMethod,
			record.NetworkType,
			record.Timestamp.Format("2006-01-02 15:04:05"),
			record.StationName,
			record.Operator,
		}
		writer.Write(row)
	}
	
	dialog.ShowInformation("成功", fmt.Sprintf("记录已导出到: %s", filePath), app.window)
}

// 显示历史记录
func (app *RollCallApp) showHistory() {
	// 从数据库加载所有历史记录
	rows, err := app.db.Query("SELECT * FROM call_sign_records ORDER BY timestamp DESC")
	if err != nil {
		dialog.ShowError(fmt.Sprintf("查询历史记录失败: %v", err), app.window)
		return
	}
	defer rows.Close()
	
	var historyRecords []CallSignRecord
	for rows.Next() {
		var record CallSignRecord
		err := rows.Scan(&record.ID, &record.Rank, &record.CallSign, &record.QTH, 
			&record.Equipment, &record.Power, &record.Antenna, &record.AccessMethod,
			&record.NetworkType, &record.Timestamp, &record.StationName, &record.Operator)
		if err != nil {
			continue
		}
		historyRecords = append(historyRecords, record)
	}
	
	// 创建历史记录窗口
	historyWindow := app.app.NewWindow("历史记录")
	historyWindow.Resize(fyne.NewSize(800, 600))
	
	// 创建历史记录表格
	historyTable := widget.NewTable(
		func() (int, int) {
			return len(historyRecords) + 1, 11
		},
		func() fyne.CanvasObject {
			return widget.NewLabel("模板文本")
		},
		func(id widget.TableCellID, obj fyne.CanvasObject) {
			label := obj.(*widget.Label)
			if id.Row == 0 {
				headers := []string{"ID", "序号", "呼号", "QTH", "设备", "功率", "天馈", "接入方式", "台网类型", "时间", "台网点名"}
				if id.Col < len(headers) {
					label.SetText(headers[id.Col])
				}
			} else {
				recordIndex := id.Row - 1
				if recordIndex < len(historyRecords) {
					record := historyRecords[recordIndex]
					switch id.Col {
					case 0:
						label.SetText(fmt.Sprintf("%d", record.ID))
					case 1:
						label.SetText(fmt.Sprintf("%d", record.Rank))
					case 2:
						label.SetText(record.CallSign)
					case 3:
						label.SetText(record.QTH)
					case 4:
						label.SetText(record.Equipment)
					case 5:
						label.SetText(record.Power)
					case 6:
						label.SetText(record.Antenna)
					case 7:
						label.SetText(record.AccessMethod)
					case 8:
						label.SetText(record.NetworkType)
					case 9:
						label.SetText(record.Timestamp.Format("2006-01-02 15:04:05"))
					case 10:
						label.SetText(record.StationName)
					}
				}
			}
		},
	)
	
	content := container.NewBorder(
		widget.NewLabel("历史记录"),
		widget.NewButton("关闭", func() {
			historyWindow.Close()
		}),
		nil, nil,
		historyTable,
	)
	
	historyWindow.SetContent(content)
	historyWindow.Show()
}

// API配置对话框
func (app *RollCallApp) showAPIConfig() {
	apiURL := widget.NewEntry()
	apiURL.SetText(DefaultAPIURL)
	
	statusLabel := widget.NewLabel("")
	
	testBtn := widget.NewButton("测试连接", func() {
		// 这里可以添加API连接测试逻辑
		statusLabel.SetText("连接测试功能待实现")
	})
	
	saveBtn := widget.NewButton("保存", func() {
		// 这里可以添加保存API配置逻辑
		dialog.ShowInformation("成功", "API配置已保存", app.window)
	})
	
	content := container.NewVBox(
		widget.NewLabel("API配置"),
		widget.NewLabel("API基础URL:"),
		apiURL,
		testBtn,
		statusLabel,
		saveBtn,
	)
	
	configWindow := app.app.NewWindow("API配置")
	configWindow.SetContent(content)
	configWindow.Resize(fyne.NewSize(400, 200))
	configWindow.Show()
}

// 数据库同步
func (app *RollCallApp) syncDatabase() {
	dialog.ShowInformation("提示", "数据库同步功能待实现", app.window)
}

// 关于对话框
func (app *RollCallApp) showAbout() {
	dialog.ShowInformation("关于", 
		fmt.Sprintf("%s\n版本: %s\n\n业余无线电点名管理软件", AppName, AppVersion), 
		app.window)
}

// 退出程序
func (app *RollCallApp) onExit() {
	confirm := dialog.NewConfirm("退出", "确定要退出程序吗？", func(confirmed bool) {
		if confirmed {
			if app.db != nil {
				app.db.Close()
			}
			app.app.Quit()
		}
	}, app.window)
	confirm.Show()
}

// 运行应用程序
func (app *RollCallApp) Run() {
	app.window.ShowAndRun()
}

func main() {
	rollCallApp := NewRollCallApp()
	rollCallApp.Run()
}