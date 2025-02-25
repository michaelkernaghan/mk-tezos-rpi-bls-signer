#include "EPD_2in13_V4.h"
#include "GT1151.h"
#include "Test.h"

extern GT1151_Dev Dev_Now, Dev_Old;
extern int IIC_Address;
static pthread_t t1_2in13_V4;
UBYTE flag_t_2in13_V4 = 1;

char *PhotoPath_S_2in13_V4[7] = {
    "./pic/2in13/Photo_1_0.bmp", "./pic/2in13/Photo_1_1.bmp",
    "./pic/2in13/Photo_1_2.bmp", "./pic/2in13/Photo_1_3.bmp",
    "./pic/2in13/Photo_1_4.bmp", "./pic/2in13/Photo_1_5.bmp",
    "./pic/2in13/Photo_1_6.bmp",
};
char *PhotoPath_L_2in13_V4[7] = {
    "./pic/2in13/Photo_2_0.bmp", "./pic/2in13/Photo_2_1.bmp",
    "./pic/2in13/Photo_2_2.bmp", "./pic/2in13/Photo_2_3.bmp",
    "./pic/2in13/Photo_2_4.bmp", "./pic/2in13/Photo_2_5.bmp",
    "./pic/2in13/Photo_2_6.bmp",
};
char *PagePath_2in13_V4[4] = {
    "./pic/2in13/Menu.bmp", "./pic/2in13/White_board.bmp",
    "./pic/2in13/Photo_1.bmp", "./pic/2in13/Photo_2.bmp"};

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

void Show_Photo_Small_2in13_V4(UBYTE small) {
  for (UBYTE t = 1; t < 5; t++) {
    // printf("t= %d , small= %d \r\n", t, small);
    if (small * 2 + t > 6)
      GUI_ReadBmp(PhotoPath_S_2in13_V4[0], (t - 1) / 2 * 45 + 2,
                  (t % 2) * 124 + 2);
    else
      GUI_ReadBmp(PhotoPath_S_2in13_V4[small * 2 + t], (t - 1) / 2 * 45 + 2,
                  (t % 2) * 124 + 2);
  }
}

void Show_Photo_Large_2in13_V4(UBYTE large) {
  if (large > 6)
    GUI_ReadBmp(PhotoPath_L_2in13_V4[0], 2, 2);
  else
    GUI_ReadBmp(PhotoPath_L_2in13_V4[large], 2, 2);
}

// Entry point
int TestCode_2in13_V4(void) {
  IIC_Address = 0x14;

  UDOUBLE i = 0, j = 0, k = 0;
  UBYTE Page = 0, Photo_L = 0, Photo_S = 0;
  UBYTE ReFlag = 0, SelfFlag = 0;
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

    /* // k++; */
    /* if (i > 12 || ReFlag == 1) { */
    /*   if (Page == 1 && SelfFlag != 1) */
    /*     EPD_2in13_V4_Display_Partial(BlackImage); */
    /*   else */
    /*     EPD_2in13_V4_Display_Partial_Wait(BlackImage); */
    /*   i = 0; */
    /*   k = 0; */
    /*   j++; */
    /*   ReFlag = 0; */
    /*   printf("*** Draw Refresh ***\r\n"); */
    /* } else if (k++ > (30000000 / sleep) && i > 0 && Page == 1) { */
    /*   EPD_2in13_V4_Display_Partial(BlackImage); */
    /*   i = 0; */
    /*   k = 0; */
    /*   j++; */
    /*   printf("*** Overtime Refresh ***\r\n"); */
    /* } else if (j > 100 || SelfFlag) { */
    /*   SelfFlag = 0; */
    /*   j = 0; */
    /*   EPD_2in13_V4_Init(EPD_2IN13_V4_FULL); */
    /*   EPD_2in13_V4_Display_Base(BlackImage); */
    /*   EPD_2in13_V4_Init(EPD_2IN13_V4_PART); */
    /*   printf("--- Self Refresh ---\r\n"); */
    /* } */

    if (GT_Scan() == 1 || (Dev_Now.X[0] == Dev_Old.X[0] &&
                           Dev_Now.Y[0] == Dev_Old.Y[0])) { // No new touch
      // printf("%d %d \r\n", j, SelfFlag);
      // printf("No new touch \r\n");
      continue;
    }

    if (Dev_Now.TouchpointFlag) {
      i++;
      Dev_Now.TouchpointFlag = 0;

      if (Page == 0 && ReFlag == 0) { // main menu
        if (Dev_Now.X[0] > 74 && Dev_Now.X[0] < 112 && Dev_Now.Y[0] > 10 &&
            Dev_Now.Y[0] < 48) {
          printf("OK button ...\r\n");
        } else if (Dev_Now.X[0] > 84 && Dev_Now.X[0] < 112 &&
                   Dev_Now.Y[0] > 58 && Dev_Now.Y[0] < 96) {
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
  }
  return 0;
}
