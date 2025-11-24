package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"net/url"
	"strings"
	"time"
)

// PiStarClient Pi-Star盒子客户端
type PiStarClient struct {
	BaseURL    string
	Username   string
	Password   string
	HTTPClient *http.Client
}

// PiStarResponse Pi-Star盒子响应
type PiStarResponse struct {
	Success bool        `json:"success"`
	Message string      `json:"message"`
	Data    interface{} `json:"data,omitempty"`
}

// NewPiStarClient 创建新的Pi-Star客户端
func NewPiStarClient(baseURL, username, password string) *PiStarClient {
	return &PiStarClient{
		BaseURL:  strings.TrimSuffix(baseURL, "/"),
		Username: username,
		Password: password,
		HTTPClient: &http.Client{
			Timeout: 30 * time.Second,
		},
	}
}

// TestConnection 测试Pi-Star盒子连接
func (client *PiStarClient) TestConnection() (bool, error) {
	// 测试路径列表
	testPaths := []string{
		"/admin/index.php",
		"/index.php",
		"/",
		"/admin/",
		"/admin",
	}
	
	for _, path := range testPaths {
		fullURL := client.BaseURL + path
		resp, err := client.HTTPClient.Get(fullURL)
		if err != nil {
			continue
		}
		defer resp.Body.Close()
		
		if resp.StatusCode == http.StatusOK {
			log.Printf("连接成功: %s", fullURL)
			return true, nil
		}
	}
	
	return false, fmt.Errorf("无法连接到Pi-Star盒子")
}

// Login 登录Pi-Star盒子
func (client *PiStarClient) Login() (bool, error) {
	loginURL := client.BaseURL + "/admin/index.php"
	
	// 创建登录表单数据
	formData := url.Values{}
	formData.Set("login", client.Username)
	formData.Set("password", client.Password)
	
	req, err := http.NewRequest("POST", loginURL, strings.NewReader(formData.Encode()))
	if err != nil {
		return false, err
	}
	
	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	
	resp, err := client.HTTPClient.Do(req)
	if err != nil {
		return false, err
	}
	defer resp.Body.Close()
	
	// 检查登录是否成功（通常重定向到成功页面或返回特定内容）
	if resp.StatusCode == http.StatusOK {
		body, _ := io.ReadAll(resp.Body)
		bodyStr := string(body)
		
		// 检查响应中是否包含登录成功的标识
		if strings.Contains(bodyStr, "Dashboard") || 
		   strings.Contains(bodyStr, "Logged in") ||
		   strings.Contains(bodyStr, "admin") {
			return true, nil
		}
	}
	
	return false, fmt.Errorf("登录失败，状态码: %d", resp.StatusCode)
}

// GetCallSigns 获取Pi-Star盒子中的呼号记录
func (client *PiStarClient) GetCallSigns() ([]string, error) {
	// 尝试不同的API端点获取呼号记录
	endpoints := []string{
		"/admin/inc/call_signs.php",
		"/admin/call_signs.php",
		"/call_signs.php",
		"/api/call_signs",
	}
	
	var callSigns []string
	
	for _, endpoint := range endpoints {
		fullURL := client.BaseURL + endpoint
		resp, err := client.HTTPClient.Get(fullURL)
		if err != nil {
			continue
		}
		defer resp.Body.Close()
		
		if resp.StatusCode == http.StatusOK {
			body, err := io.ReadAll(resp.Body)
			if err != nil {
				continue
			}
			
			// 尝试解析JSON响应
			var data map[string]interface{}
			if err := json.Unmarshal(body, &data); err == nil {
				if calls, ok := data["call_signs"].([]interface{}); ok {
					for _, call := range calls {
						if callStr, ok := call.(string); ok {
							callSigns = append(callSigns, callStr)
						}
					}
					break
				}
			}
			
			// 尝试解析文本响应（每行一个呼号）
			lines := strings.Split(string(body), "\n")
			for _, line := range lines {
				line = strings.TrimSpace(line)
				if line != "" && isValidCallSign(line) {
					callSigns = append(callSigns, line)
				}
			}
			
			if len(callSigns) > 0 {
				break
			}
		}
	}
	
	return callSigns, nil
}

// GetDashboardInfo 获取Pi-Star盒子仪表板信息
func (client *PiStarClient) GetDashboardInfo() (map[string]interface{}, error) {
	dashboardURL := client.BaseURL + "/admin/index.php"
	
	req, err := http.NewRequest("GET", dashboardURL, nil)
	if err != nil {
		return nil, err
	}
	
	resp, err := client.HTTPClient.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	
	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("获取仪表板信息失败，状态码: %d", resp.StatusCode)
	}
	
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, err
	}
	
	info := make(map[string]interface{})
	info["status_code"] = resp.StatusCode
	info["content_length"] = len(body)
	
	// 解析HTML内容获取关键信息
	content := string(body)
	
	// 提取呼号信息
	if strings.Contains(content, "Callsign") {
		// 这里可以添加更复杂的HTML解析逻辑
		info["has_callsign_info"] = true
	}
	
	// 提取连接状态
	if strings.Contains(content, "Connected") {
		info["connection_status"] = "Connected"
	} else if strings.Contains(content, "Disconnected") {
		info["connection_status"] = "Disconnected"
	}
	
	return info, nil
}

// SendCallSign 发送呼号到Pi-Star盒子
func (client *PiStarClient) SendCallSign(callSign, qth, equipment string) (bool, error) {
	sendURL := client.BaseURL + "/admin/api/call_sign"
	
	// 创建发送数据
	sendData := map[string]string{
		"call_sign": callSign,
		"qth":       qth,
		"equipment": equipment,
		"timestamp": time.Now().Format("2006-01-02 15:04:05"),
	}
	
	jsonData, err := json.Marshal(sendData)
	if err != nil {
		return false, err
	}
	
	req, err := http.NewRequest("POST", sendURL, bytes.NewBuffer(jsonData))
	if err != nil {
		return false, err
	}
	
	req.Header.Set("Content-Type", "application/json")
	
	resp, err := client.HTTPClient.Do(req)
	if err != nil {
		return false, err
	}
	defer resp.Body.Close()
	
	return resp.StatusCode == http.StatusOK, nil
}

// isValidCallSign 验证呼号格式
func isValidCallSign(callSign string) bool {
	if len(callSign) < 3 || len(callSign) > 10 {
		return false
	}
	
	// 基本呼号格式验证
	// 呼号通常包含字母和数字，以字母开头
	if !isLetter(callSign[0]) {
		return false
	}
	
	hasDigit := false
	for i := 1; i < len(callSign); i++ {
		char := callSign[i]
		if isDigit(char) {
			hasDigit = true
		} else if !isLetter(char) {
			return false
		}
	}
	
	return hasDigit
}

func isLetter(c byte) bool {
	return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z')
}

func isDigit(c byte) bool {
	return c >= '0' && c <= '9'
}

// PiStarConfig Pi-Star盒子配置
type PiStarConfig struct {
	DefaultURL string `json:"default_url"`
	Username   string `json:"username"`
	Password   string `json:"password"`
	Enabled    bool   `json:"enabled"`
}

// DefaultPiStarConfig 默认Pi-Star配置
func DefaultPiStarConfig() PiStarConfig {
	return PiStarConfig{
		DefaultURL: "http://192.168.119.40",
		Username:   "admin",
		Password:   "password",
		Enabled:    true,
	}
}