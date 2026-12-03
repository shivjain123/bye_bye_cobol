       IDENTIFICATION DIVISION.
       PROGRAM-ID. TRIMTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-NAME     PIC X(10) VALUE 'AB'.
       01 WS-PAD      PIC X(6)  VALUE '  XY  '.
       01 WS-BLANK    PIC X(4)  VALUE SPACES.
       01 WS-TABLE.
          05 WS-ITEM  PIC X(5) OCCURS 3.
       01 WS-I        PIC 9.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 'ONE  ' TO WS-ITEM(1).
           MOVE 'TWO  ' TO WS-ITEM(2).
           MOVE 2 TO WS-I.
           DISPLAY "[" FUNCTION TRIM(WS-NAME TRAILING) "]".
           DISPLAY "[" FUNCTION TRIM(WS-PAD LEADING) "]".
           DISPLAY "[" FUNCTION TRIM(WS-PAD) "]".
           DISPLAY "[" WS-ITEM(1) "]".
           DISPLAY "[" WS-ITEM (WS-I) "]".
           DISPLAY "[" FUNCTION TRIM(WS-ITEM (WS-I) TRAILING) "]".
           DISPLAY "[" FUNCTION TRIM(WS-BLANK) "]".
           DISPLAY FUNCTION UPPER-CASE(WS-NAME).
           STOP RUN.