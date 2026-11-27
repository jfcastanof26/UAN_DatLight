/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Main program body
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2026 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"
#include "usb_device.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include "usbd_cdc_if.h"
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
#define MAX_BLOCK 4096U
#define RX_DMA_SIZE 8192U
#define ARM_TIMEOUT_MS 10000U
#define RUN_TIMEOUT_MS 2500U
#define GUARD_MS 3U
#define ROLE_ECHO_INIT 0U
#define ROLE_ECHO_REPLY 1U
#define ROLE_SIMPLEX_TX 2U
#define ROLE_SIMPLEX_RX 3U

/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/
UART_HandleTypeDef huart1;
DMA_HandleTypeDef hdma_usart1_rx;
DMA_HandleTypeDef hdma_usart1_tx;

/* USER CODE BEGIN PV */
/* DMA-accessible SRAM. RX circular buffer never wraps in a valid test. */
static uint8_t uart_rx_dma[RX_DMA_SIZE], uart_tx_dma[MAX_BLOCK];
static volatile uint32_t rx_wraps, tx_complete, last_error;
static volatile uint32_t errors_pe, errors_ne, errors_fe, errors_ore, errors_dma, error_events;
static uint32_t block_len, seed, received, checked, mismatch, bit_errors, fault;
static uint32_t armed_at, started_at, rx_last, tx_started_at, elapsed;
static volatile uint32_t tx_ended_at;
static uint8_t role_mode, state, phase;
static uint8_t waits_for_rx(void) { return role_mode == ROLE_ECHO_REPLY || role_mode == ROLE_SIMPLEX_RX; }
static uint32_t rx_target(void) { return role_mode == ROLE_SIMPLEX_TX ? 0U : block_len; }
static char cmd[128], reply[512];
static uint32_t cmd_len;
static uint8_t cmd_overflow, reply_pending;
extern void Bridge_USB_Task(void);
extern uint8_t Bridge_USB_Send(uint8_t *buf, uint16_t len);
/* state: 0 idle, 1 armed, 2 running, 3 done.
 * phase: 0 waiting for block/start, 1 TX active, 2 waiting for echo, 3 quiet check. */

/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
static void MX_GPIO_Init(void);
static void MX_DMA_Init(void);
static void MX_USART1_UART_Init(void);
/* USER CODE BEGIN PFP */

/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
static uint8_t pattern(uint32_t index)
{
  return (uint8_t)(seed + index);
}

static uint32_t popcount8(uint8_t v)
{
  uint32_t count=0;
  while (v) { count += v & 1U; v >>= 1; }
  return count;
}

static void snapshot_rx(void)
{
  uint32_t n = __HAL_DMA_GET_COUNTER(huart1.hdmarx);
  if (rx_wraps || n == 0U || n > RX_DMA_SIZE) {
    fault |= 2U;
    return;
  }
  uint32_t count = RX_DMA_SIZE - n;
  if (count < received) { fault |= 2U; return; }
  if (count != received) rx_last=HAL_GetTick();
  received=count;
  __DMB();
  while (checked < received && checked < rx_target()) {
    uint8_t diff = uart_rx_dma[checked] ^ pattern(checked);
    if (diff) { mismatch++; bit_errors += popcount8(diff); }
    checked++;
  }
  if (received > rx_target()) fault |= 32U;
}

static void finish_test(uint32_t reason)
{
  fault |= reason;
  if (!error_events) snapshot_rx();
  if (error_events) fault |= 1U;
  (void)HAL_UART_Abort(&huart1);
  elapsed=HAL_GetTick()-(state==2 ? started_at : armed_at);
  state=3;
}

static void launch_tx(void)
{
  tx_started_at=HAL_GetTick();
  tx_complete=0;
  phase=1;
  if (HAL_UART_Transmit_DMA(&huart1,uart_tx_dma,(uint16_t)block_len)!=HAL_OK)
    finish_test(8U);
}

static void Test_Task(void)
{
  if (state!=1 && state!=2) return;
  if (error_events) { finish_test(1U); return; }
  snapshot_rx();
  if (fault) { finish_test(0U); return; }
  uint32_t now=HAL_GetTick();
  if (state==1) {
    if (waits_for_rx() && received) { state=2; started_at=now; }
    else {
      if (received) finish_test(64U);
      else if (now-armed_at>=ARM_TIMEOUT_MS) finish_test(4U);
      return;
    }
  }
  if (now-started_at>=RUN_TIMEOUT_MS) { finish_test(4U); return; }
  if (phase==0 && role_mode==ROLE_SIMPLEX_RX && received==block_len && now-rx_last>=GUARD_MS) {
    finish_test(0U);
    return;
  }
  if (phase==0 && role_mode==ROLE_ECHO_REPLY && received==block_len && now-rx_last>=GUARD_MS) {
    /* Return the received bytes themselves, even if they differ from the pattern. */
    memcpy(uart_tx_dma,uart_rx_dma,block_len);
    launch_tx();
    return;
  }
  if (phase==1 && tx_complete) {
    phase=(role_mode==ROLE_ECHO_INIT) ? 2 : 3;
  }
  if (phase==2 && received==block_len) phase=3;
  if (phase==3 && now-rx_last>=GUARD_MS && now-tx_ended_at>=GUARD_MS) {
    finish_test(received==rx_target() ? 0U : 4U);
  }
}

static void set_reply(const char *s)
{
  snprintf(reply,sizeof(reply),"%s\n",s); reply_pending=1;
}

static void handle_command(char *s)
{
  unsigned long n, spec, role; char trailing;
  if (!strcmp(s,"ID")) { set_reply("OK DATLIGHT UART V1.1 2000000 8N1"); return; }
  if (!strcmp(s,"STATUS")) {
    snprintf(reply,sizeof(reply),"OK STATE %u\n",state); reply_pending=1; return;
  }
  if (!strcmp(s,"RESULTS")) {
    if (state!=3) { set_reply("ERR NOT_DONE"); return; }
    snprintf(reply,sizeof(reply),
      "OK TX=%lu RX=%lu TARGET=%lu CHECKED=%lu MISMATCH=%lu BIT_ERRORS=%lu "
      "PE=%lu NE=%lu FE=%lu ORE=%lu DMA=%lu EVENTS=%lu LAST_ERROR=%lu "
      "FAULT=%lu TX_MS=%lu TEST_MS=%lu\n",
      (unsigned long)(tx_complete ? block_len : 0U),(unsigned long)received,
      (unsigned long)block_len,(unsigned long)checked,(unsigned long)mismatch,(unsigned long)bit_errors,
      (unsigned long)errors_pe,(unsigned long)errors_ne,(unsigned long)errors_fe,(unsigned long)errors_ore,
      (unsigned long)errors_dma,(unsigned long)error_events,(unsigned long)last_error,(unsigned long)fault,
      (unsigned long)(tx_complete ? tx_ended_at-tx_started_at : 0U),(unsigned long)elapsed);
    reply_pending=1; return;
  }
  if (!strcmp(s,"STOP")) {
    if (state==1 || state==2) finish_test(16U);
    set_reply("OK STOP"); return;
  }
  if (!strcmp(s,"START")) {
    if (state!=1 || waits_for_rx()) { set_reply("ERR STATE"); return; }
    state=2; started_at=HAL_GetTick();
    launch_tx(); set_reply("OK START"); return;
  }
  if (sscanf(s,"ARM %lu %lu %lu %c",&n,&spec,&role,&trailing)==3) {
    if (state==1 || state==2) { set_reply("ERR BUSY"); return; }
    if (!n || n>MAX_BLOCK || spec>255 || role>ROLE_SIMPLEX_RX) { set_reply("ERR CONFIG"); return; }
    (void)HAL_UART_Abort(&huart1);
    __HAL_UART_CLEAR_OREFLAG(&huart1);
    rx_wraps=tx_complete=last_error=0;
    errors_pe=errors_ne=errors_fe=errors_ore=errors_dma=error_events=0;
    received=checked=mismatch=bit_errors=fault=0;
    started_at=rx_last=tx_started_at=tx_ended_at=elapsed=0;
    block_len=(uint32_t)n; seed=(uint32_t)spec; role_mode=(uint8_t)role; phase=0;
    if (!waits_for_rx()) for (uint32_t i=0;i<block_len;i++) uart_tx_dma[i]=pattern(i);
    if (HAL_UART_Receive_DMA(&huart1,uart_rx_dma,RX_DMA_SIZE)!=HAL_OK) {
      state=0; set_reply("ERR RX_DMA"); return;
    }
    armed_at=HAL_GetTick(); state=1; set_reply("OK ARM"); return;
  }
  set_reply("ERR COMMAND");
}

/* USB OUT parser runs in main context, not inside the USB IRQ. */
void Test_CDC_Input(const uint8_t *buf, uint16_t len)
{
  for (uint16_t i=0;i<len;i++) {
    char c=(char)buf[i];
    if (c=='\r') continue;
    if (c=='\n') {
      if (!reply_pending) {
        if (cmd_overflow) set_reply("ERR LINE_TOO_LONG");
        else if (cmd_len) { cmd[cmd_len]=0; handle_command(cmd); }
      }
      cmd_len=0; cmd_overflow=0;
    } else if (cmd_len<sizeof(cmd)-1U && !cmd_overflow) cmd[cmd_len++]=c;
    else cmd_overflow=1;
  }
}

static void Reply_Task(void)
{
  if (reply_pending && Bridge_USB_Send((uint8_t*)reply,(uint16_t)strlen(reply))==USBD_OK)
    reply_pending=0;
}

/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */

  /* USER CODE END 1 */

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_DMA_Init();
  MX_USART1_UART_Init();
  MX_USB_DEVICE_Init();
  /* USER CODE BEGIN 2 */
/* RX DMA starts on ARM, not at boot. */

/* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
    Bridge_USB_Task();
    Reply_Task();
    Test_Task();
  }
  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  /** Configure the main internal regulator output voltage
  */
  __HAL_RCC_PWR_CLK_ENABLE();
  __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  RCC_OscInitStruct.HSEState = RCC_HSE_ON;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  RCC_OscInitStruct.PLL.PLLM = 8;
  RCC_OscInitStruct.PLL.PLLN = 336;
  RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV2;
  RCC_OscInitStruct.PLL.PLLQ = 7;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV4;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV2;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_5) != HAL_OK)
  {
    Error_Handler();
  }
}

/**
  * @brief USART1 Initialization Function
  * @param None
  * @retval None
  */
static void MX_USART1_UART_Init(void)
{

  /* USER CODE BEGIN USART1_Init 0 */

  /* USER CODE END USART1_Init 0 */

  /* USER CODE BEGIN USART1_Init 1 */

  /* USER CODE END USART1_Init 1 */
  huart1.Instance = USART1;
  huart1.Init.BaudRate = 2000000;
  huart1.Init.WordLength = UART_WORDLENGTH_8B;
  huart1.Init.StopBits = UART_STOPBITS_1;
  huart1.Init.Parity = UART_PARITY_NONE;
  huart1.Init.Mode = UART_MODE_TX_RX;
  huart1.Init.HwFlowCtl = UART_HWCONTROL_NONE;
  huart1.Init.OverSampling = UART_OVERSAMPLING_16;
  if (HAL_UART_Init(&huart1) != HAL_OK)
  {
    Error_Handler();
  }
  /* USER CODE BEGIN USART1_Init 2 */

  /* USER CODE END USART1_Init 2 */

}

/**
  * Enable DMA controller clock
  */
static void MX_DMA_Init(void)
{

  /* DMA controller clock enable */
  __HAL_RCC_DMA2_CLK_ENABLE();

  /* DMA interrupt init */
  /* DMA2_Stream2_IRQn interrupt configuration */
  HAL_NVIC_SetPriority(DMA2_Stream2_IRQn, 0, 0);
  HAL_NVIC_EnableIRQ(DMA2_Stream2_IRQn);
  /* DMA2_Stream7_IRQn interrupt configuration */
  HAL_NVIC_SetPriority(DMA2_Stream7_IRQn, 0, 0);
  HAL_NVIC_EnableIRQ(DMA2_Stream7_IRQn);

}

/**
  * @brief GPIO Initialization Function
  * @param None
  * @retval None
  */
static void MX_GPIO_Init(void)
{
/* USER CODE BEGIN MX_GPIO_Init_1 */
/* USER CODE END MX_GPIO_Init_1 */

  /* GPIO Ports Clock Enable */
  __HAL_RCC_GPIOH_CLK_ENABLE();
  __HAL_RCC_GPIOA_CLK_ENABLE();

/* USER CODE BEGIN MX_GPIO_Init_2 */
/* USER CODE END MX_GPIO_Init_2 */
}

/* USER CODE BEGIN 4 */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance==USART1) rx_wraps++;
}
void HAL_UART_TxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance==USART1) { tx_ended_at=HAL_GetTick(); tx_complete=1; }
}
void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance==USART1) {
    uint32_t e=huart->ErrorCode; last_error=e; error_events++;
    if (e & HAL_UART_ERROR_PE) errors_pe++;
    if (e & HAL_UART_ERROR_NE) errors_ne++;
    if (e & HAL_UART_ERROR_FE) errors_fe++;
    if (e & HAL_UART_ERROR_ORE) errors_ore++;
    if (e & HAL_UART_ERROR_DMA) errors_dma++;
  }
}

/* USER CODE END 4 */

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}

#ifdef  USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */
