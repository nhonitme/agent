<?php

namespace App\Http\Requests\GetDataFromTaxOffice;


use Illuminate\Foundation\Http\FormRequest;
use App\Http\Requests\BaseRequest;
use Validator;
use stdClass;

class GetDataTaxOfficeRequest extends BaseRequest
{
    /**
     * Get the validation rules that apply to the request.
     *
     * @return array
     */
    public function rules()
    {
        return [
            //
        ];
    }
    /**
     * [validation description]
     * @return [type] [description]
     */
    public function validation(){
        $_validator = Validator::make(array(),array());
        if(empty($this->CompanyCD)){
            $_validator->errors()->add('CompanyCD', 'CompanyCD: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        if(empty($this->DateFrom)){
            $_validator->errors()->add('DateFrom', 'DateFrom: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        if(empty($this->DbName)){
            $_validator->errors()->add('DbName', 'DbName: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        $dateFrom = intval($this->DateFrom);
        $date = strtotime($this->formatDate($dateFrom.''));
        $message = $this->checkDate($dateFrom);
        if(!empty($message)){
            $_validator->errors()->add('DateFrom', 'DateFrom: '. $message);
            return $_validator;
        }
        if(empty($this->DateTo)){
            $_validator->errors()->add('DateTo', 'DateTo: '. trans('lang.FILE_MANAGER_21'));
            return $_validator;
        }
        
        $dateTo = intval($this->DateTo);
        $date2 = strtotime($this->formatDate($dateTo.''));
        $message = $this->checkDate($dateTo);
        if(!empty($message)){
            $_validator->errors()->add('DateTo', 'DateTo: '. $message);
            return $_validator;
        }
        if($dateTo < $dateFrom){
            $_validator->errors()->add('DateTo', ''. trans('lang.MsgNoStartDate'));
            return $_validator;
        }
        $date1 = new \DateTime(date("Y-m-d", $date));
        $date3 = new \DateTime(date("Y-m-d", $date2));
        $interval = $date1->diff($date3);
        if($interval->days > 30){
            $_validator->errors()->add('DateTo', ''. trans('lang.MSG_SEARCH_ONE_MONTH'));
            return $_validator;
        }
        $this->DateFromNew = date('d/m/Y', $date)."T00:00:00";
        $this->DateToNew = date('d/m/Y', $date2)."T23:59:59";
        return $_validator;
    }

    private function checkDate($date){
        $message = "";
        if(strlen($date.'') != 8){
            return trans('lang.msgCorrectDateInput');
        }
        if($date && intval($date) > 20000000 && strlen(intval($date)."") != 8){
            return trans('lang.msgCorrectDateInput');
        }
        $date = strtotime($this->formatDate($date.''));
        $dateStr = date("Y-m-d", $date);
        if($dateStr === "1970-01-01"){
            return trans('lang.msgCorrectDateInput');
        }
        return $message;
    }

    private function formatDate($yyyymmdd){
        return substr($yyyymmdd, 0, 4) . "-" . substr($yyyymmdd, 4, 2) . "-" .  substr($yyyymmdd, 6, 2);
    }

    public function getData(){
        $result = new stdClass;
        $result->CompanyCD = $this->CompanyCD;
        $result->DateFrom = $this->DateFromNew;
        $result->DateTo = $this->DateToNew;
        $result->Token = "";
        $result->DbName = $this->DbName;
        return $result;
    }
}


