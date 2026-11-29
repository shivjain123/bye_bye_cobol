       IDENTIFICATION DIVISION.
       PROGRAM-ID. ACCTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-NAME     PIC X(08).
       01 WS-NUM      PIC 9(03).
       01 WS-D8       PIC X(08).
       01 WS-D6       PIC X(06).
       01 WS-TIME     PIC X(08).
       01 WS-DOW      PIC 9(01).
       PROCEDURE DIVISION.
           ACCEPT WS-NAME.
           DISPLAY 'NAME: [' WS-NAME ']'.
           ACCEPT WS-NUM.
           DISPLAY 'NUM: ' WS-NUM.
           ACCEPT WS-D8 FROM DATE YYYYMMDD.
           IF WS-D8 IS NUMERIC
               DISPLAY 'DATE8 NUMERIC'
           END-IF.
           IF WS-D8(1:2) = '20'
               DISPLAY 'CENTURY 20'
           END-IF.
           ACCEPT WS-D6 FROM DATE.
           IF WS-D6 IS NUMERIC
               DISPLAY 'DATE6 NUMERIC'
           END-IF.
           ACCEPT WS-TIME FROM TIME.
           IF WS-TIME IS NUMERIC
               DISPLAY 'TIME NUMERIC'
           END-IF.
           ACCEPT WS-DOW FROM DAY-OF-WEEK.
           IF WS-DOW >= 1 AND WS-DOW <= 7
               DISPLAY 'DOW OK'
           END-IF.
           STOP RUN.