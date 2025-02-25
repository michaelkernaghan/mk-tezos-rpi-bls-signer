#include "EPD_2in13_V4.h"
#include "GT1151.h"
#include "Test.h"

extern GT1151_Dev Dev_Now, Dev_Old;
extern int IIC_Address;
static pthread_t t1_2in13_V4;
UBYTE flag_t_2in13_V4 = 1;

void Handler_2in13_V4(int signo) {
  // System Exit
  printf("\r\nHandler:exit\r\n");
  EPD_2in13_V4_Sleep();
  DEV_Delay_ms(2000);
  flag_t_2in13_V4 = 0;
  pthread_join(t1_2in13_V4, NULL);
  DEV_ModuleExit();
  exit(0);
}

void *pthread_irq_2in13_V4(void *arg) {
  while (flag_t_2in13_V4) {
    if (DEV_Digital_Read(INT) == 0) {
      Dev_Now.Touch = 1;
    } else {
      Dev_Now.Touch = 0;
    }
    // Previous was 0.01
    DEV_Delay_ms(0.1);
  }
  printf("thread:exit\r\n");
  pthread_exit(NULL);
}

// Entry point
int TestCode_2in13_V4(void) {
  IIC_Address = 0x14;

  signal(SIGINT, Handler_2in13_V4);
  DEV_ModuleInit();

  // 100% CPU that we need to optimize
  pthread_create(&t1_2in13_V4, NULL, pthread_irq_2in13_V4, NULL);

  EPD_2in13_V4_Init(EPD_2IN13_V4_FULL);

  EPD_2in13_V4_Clear();

  GT_Init();
  DEV_Delay_ms(100);
  // Create a new image cache
  UBYTE *BlackImage;

  // Screen size is 122x250
  UWORD Imagesize =
      ((EPD_2in13_V4_WIDTH % 8 == 0) ? (EPD_2in13_V4_WIDTH / 8)
                                     : (EPD_2in13_V4_WIDTH / 8 + 1)) *
      EPD_2in13_V4_HEIGHT;
  if ((BlackImage = (UBYTE *)malloc(Imagesize)) == NULL) {
    printf("Failed to apply for black memory...\r\n");
    return -1;
  }

  int32_t digit = 5;

  printf("Display init screen\r\n");
  Paint_NewImage(BlackImage, EPD_2in13_V4_WIDTH, EPD_2in13_V4_HEIGHT, 0, WHITE);
  Paint_SelectImage(BlackImage);
  Paint_SetMirroring(MIRROR_ORIGIN);
  Paint_Clear(WHITE);
  GUI_ReadBmp("./pic/pwd_input.bmp", 0, 0);
  Paint_SetRotate(270);
  Paint_DrawNum(112, 60, digit, &Font24, BLACK, WHITE);
  Paint_SetRotate(270);
  Paint_DrawString_EN(10, 37, "Password: 0123456789", &Font16, WHITE, BLACK);
  Paint_SetRotate(0);
  EPD_2in13_V4_Display(BlackImage);
  EPD_2in13_V4_Init(EPD_2IN13_V4_PART);
  EPD_2in13_V4_Display_Partial_Wait(BlackImage);

  int sleep = 100;

  while (1) {
    usleep(sleep * 1000);

    if (GT_Scan() == 1 || (Dev_Now.X[0] == Dev_Old.X[0] &&
                           Dev_Now.Y[0] == Dev_Old.Y[0])) { // No new touch
      continue;
    }

    if (Dev_Now.TouchpointFlag) {
      Dev_Now.TouchpointFlag = 0;

      if (Dev_Now.X[0] > 74 && Dev_Now.X[0] < 112 && Dev_Now.Y[0] > 10 &&
          Dev_Now.Y[0] < 48) {
        printf("OK button ...\r\n");
      } else if (Dev_Now.X[0] > 84 && Dev_Now.X[0] < 112 && Dev_Now.Y[0] > 58 &&
                 Dev_Now.Y[0] < 96) {
        printf("Plus button ...\r\n");
        digit++;
      } else if (Dev_Now.X[0] > 84 && Dev_Now.X[0] < 112 &&
                 Dev_Now.Y[0] > 106 && Dev_Now.Y[0] < 144) {
        printf("Digit button ...\r\n");
      } else if (Dev_Now.X[0] > 84 && Dev_Now.X[0] < 112 &&
                 Dev_Now.Y[0] > 154 && Dev_Now.Y[0] < 192) {
        printf("Minus button ...\r\n");
        digit--;
      } else if (Dev_Now.X[0] > 84 && Dev_Now.X[0] < 112 &&
                 Dev_Now.Y[0] > 202 && Dev_Now.Y[0] < 240) {
        printf("Erase button ...\r\n");
      }
    }
  }
  return 0;
}
