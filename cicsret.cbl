       IDENTIFICATION DIVISION.
       PROGRAM-ID. CICSRET.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-MODE   PIC X VALUE 'R'.
       PROCEDURE DIVISION.
       MAIN-PARA.
           DISPLAY "MAIN START".
           PERFORM SUB-PARA.
           DISPLAY "BACK IN MAIN".
           EXEC CICS RETURN
           END-EXEC.
       NEXT-PARA.
           DISPLAY "FELL INTO NEXT".
       SUB-PARA.
           DISPLAY "IN SUB".
           IF WS-MODE = 'R'
               EXEC CICS XCTL PROGRAM('OTHER')
               END-EXEC
           END-IF.
           DISPLAY "SUB DONE".